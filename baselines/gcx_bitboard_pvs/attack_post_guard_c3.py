"""Single-module variants of the frozen 03-v2 champion for round one."""
from time import perf_counter

from board import A, CAPTURE_PAIRS, D, EDGE, EMPTY, K, RAYS, X
from evaluate import evaluate
import finalists
from search import Search, _Deadline, WIN_THRESHOLD


def _lanes_after(cells, src, dst):
    mask=0
    for i,ray in enumerate(RAYS[dst]):
        for q in ray:
            if q==src or cells[q]==X:
                continue
            if cells[q]!=EMPTY:
                break
            if q in EDGE:
                mask|=1<<i
                break
    return mask


def _escape_forks(state):
    king,_,_=state.king_and_counts()
    cells=state.cells
    mask=0
    fork_count=0
    for i,ray in enumerate(RAYS[king]):
        for q in ray:
            if cells[q]==X:
                continue
            if cells[q]!=EMPTY:
                break
            if q in EDGE:
                mask|=1<<i
            elif _lanes_after(cells,king,q).bit_count()>=2:
                fork_count+=1
    return mask.bit_count(),fork_count


def new_evaluation(state):
    """D-only: treat independent escape routes as more urgent than material."""
    open_now,forks=_escape_forks(state)
    return evaluate(state,0)+24*open_now+16*min(forks,4)


class ForkGuard(Search):
    """C-only: conditional three-ply attack rescue after the ordinary search."""
    @staticmethod
    def _danger(state):
        opened,forks=_escape_forks(state)
        return opened>0 or forks>0

    def _defender_force(self,state,seen,quick):
        self._check_time()
        outcome=state.terminal(False,seen)
        if outcome is not None:
            return outcome==1
        if self._winning_move(state,False) is not None:
            return True
        key=state.key(False)
        seen.add(key)
        king=state.king_and_counts()[0]
        cells=state.cells
        try:
            all_moves=state.moves(False)
            if quick:
                all_moves=[m for m in all_moves if m[0]==king and _lanes_after(cells,*m).bit_count()>=2]
            else:
                all_moves.sort(key=lambda m:m[0]==king,reverse=True)
            for m in all_moves:
                self._check_time()
                t=state.push(m)
                try:
                    out=state.terminal(True,seen)
                    if out is not None:
                        if out==1:return True
                        continue
                    akey=state.key(True)
                    seen.add(akey)
                    try:
                        safe_reply=False
                        for r in state.moves(True):
                            self._check_time()
                            u=state.push(r)
                            try:
                                end=state.terminal(False,seen)
                                if end!=1 and (end is not None or self._winning_move(state,False) is None):
                                    safe_reply=True
                                    break
                            finally:state.pop(u)
                        if not safe_reply:return True
                    finally:seen.remove(akey)
                finally:state.pop(t)
            return False
        finally:seen.remove(key)

    def repair(self,state,selected,history,deadline):
        self._hard_deadline=deadline
        seen=set(history)|{state.key(True)}
        def defended(move,quick):
            t=state.push(move)
            try:return not self._defender_force(state,seen,quick=quick)
            finally:state.pop(t)
        try:
            if defended(selected,True):return selected
            rows=[]
            for move in state.moves(True):
                if move==selected:continue
                self._check_time()
                tok=state.push(move)
                try:
                    outcome=state.terminal(False,seen)
                    if outcome is not None and outcome<=0:return move
                    if outcome is not None:continue
                    opened,forks=_escape_forks(state)
                    if opened==0:
                        rows.append((forks,self.evaluate(state),move))
                finally:state.pop(tok)
            for _,_,m in sorted(rows):
                if defended(m,False):return m
        except _Deadline:pass
        return selected

    def choose(self,state,attack,history,hard_deadline,base,adaptive,**kwargs):
        if not attack or base<.10 or not self._danger(state):
            return super().choose(state,attack,history,hard_deadline,base,adaptive,**kwargs)
        pocket=min(.19,base*.16)
        picked=super().choose(state,attack,history,hard_deadline-pocket,base-pocket,adaptive,**kwargs)
        if picked is None or self.last_score is not None and abs(self.last_score)>=WIN_THRESHOLD:
            return picked
        return self.repair(state,picked,history,min(hard_deadline,perf_counter()+pocket))


def make_player(bot_id,stage='development'):
    b=finalists.make_player('03','finals')
    if bot_id=='attack-fork-d1':
        b.attacker.search=Search(0,new_evaluation)
    elif bot_id=='attack-guard-c1':
        b.attacker.search=ForkGuard(0,lambda s:evaluate(s,0))
    else:raise KeyError(bot_id)
    return b


class Player:
    def __init__(self):
        self._impl=make_player('attack-guard-c1')
        self.attacker=self._impl.attacker
        self.defender=self._impl.defender

    def play_attacker(self, board):
        return self._impl.play_attacker(board)

    def play_defender(self, board):
        return self._impl.play_defender(board)

    @property
    def last_nodes(self):
        return self._impl.last_nodes

    @property
    def last_depth(self):
        return self._impl.last_depth


class Player(Player):
    def __init__(self):
        super().__init__()
        from time import perf_counter
        prior=self.attacker.search
        exact=ForkGuard(prior.variant,prior.evaluate)
        select=prior.choose
        def choose(state,attack,seen,deadline,base,adaptive,**kwargs):
            if not attack or base<.08 or ForkGuard._danger(state):
                return select(state,attack,seen,deadline,base,adaptive,**kwargs)
            reserve=min(.19,base*.17)
            preferred=select(state,attack,seen,deadline-reserve,base-reserve,adaptive,**kwargs)
            if preferred is None:return None
            token=state.push(preferred)
            try:
                end=state.terminal(False);risk=end is None and any(_escape_forks(state))
            finally:state.pop(token)
            return exact.repair(state,preferred,seen,min(deadline,perf_counter()+reserve)) if risk else preferred
        prior.choose=choose
