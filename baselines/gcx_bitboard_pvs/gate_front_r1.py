"""Handwritten sparring partners. Neither training nor external packages."""
from dataclasses import replace
from math import inf, sqrt, tanh
from random import Random, getrandbits
from time import perf_counter

from board import A, ADJACENT, CAPTURE_PAIRS, D, EDGE, EMPTY, K, RAYS, X
from evaluate import DISTANCE, pressure
from player import Bot, COMBINATIONS
from search import MATE, Search, _Deadline

ZONE = tuple(tuple(q for q in range(81) if max(abs(q//9-k//9),abs(q%9-k%9))<=2) for k in range(81))


def routes(state, king):
    """Open rook corridors, and distinct next-ray choices after a king step."""
    cells=state.cells
    links=[]
    mask=0
    for i, ray in enumerate(RAYS[king]):
        for q in ray:
            p=cells[q]
            if p == X:
                continue
            if p != EMPTY:
                break
            links.append((q,i))
            if q in EDGE:
                mask |= 1<<i
    ideas=[]
    for q, i in links:
        if q in EDGE:
            continue
        exits=0
        for j in ((i-1)%4,(i+1)%4):
            for t in RAYS[q][j]:
                if cells[t] == X:
                    continue
                if cells[t] != EMPTY:
                    break
                if t in EDGE:
                    exits+=1
                    break
        if exits:
            ideas.append((q,i,exits))
    return mask.bit_count(), links, ideas


def corridor_eval(state):
    king, na, nd = state.king_and_counts()
    rays, links, ideas = routes(state, king)
    # Opposite gaps and perpendicular forks survive a single blockade more often.
    access=sum(min(2,sum(j==i for _,j,_ in ideas)) for i in range(4))
    two_exits=sum(exits>1 for _,_,exits in ideas)
    near=sum(state.cells[i]==A for i in ZONE[king])
    return 5*(nd-8)+4*(16-na)+36*rays+6*access+5*min(two_exits,3)+len(links)-5*near-pressure(state.cells,king)


def fast_eval(state):
    king,na,nd=state.king_and_counts()
    cells=state.cells
    rays=mobility=0
    for ray in RAYS[king]:
        for q in ray:
            if cells[q]==X:
                continue
            if cells[q]!=EMPTY:
                break
            mobility+=1
            rays+=q in EDGE
    return 6*(nd-8)+3*(16-na)+min(mobility,10)*2+4*(4-DISTANCE[king])+29*rays-pressure(cells,king)


def prior(state, attack, move, king):
    cells=state.cells
    src,dst=move
    if not attack and src==king and dst in EDGE:
        return 60
    t=0
    if attack:
        t += 5*(dst in ADJACENT[king])
        t += 2*((dst//9==king//9 or dst%9==king%9) and not (src//9==king//9 or src%9==king%9))
        t += 4*sum(cells[v]==D and cells[s] in (A,X) and s!=src for v,s in CAPTURE_PAIRS[dst])
    else:
        if src==king:
            t+=2+2*(DISTANCE[src]-DISTANCE[dst])
        t+=4*sum(cells[v]==A and cells[s] in (D,K,X) and s!=src for v,s in CAPTURE_PAIRS[dst])
    return t


class Node:
    __slots__=('visits','value','children','todo','turn')
    def __init__(self,turn):
        self.visits=0
        self.value=0.0
        self.children=[]
        self.todo=None
        self.turn=turn


class GuidedSearch(Search):
    def __init__(self, hybrid=False):
        super().__init__(2,fast_eval)
        self.hybrid=hybrid
        self.random=Random(getrandbits(64))
        self.tactical_wins=Search(3,fast_eval)

    def _ordered_arms(self,state,attack):
        king=state.king_and_counts()[0]
        rows=[(prior(state,attack,m,king),self.random.random(),m) for m in state.moves(attack)]
        rows.sort(reverse=True)
        return rows

    def rollout(self,state,turn,seen,start_depth):
        undo=[]
        try:
            for _ in range(4):
                self._check_time()
                end=state.terminal(turn,seen)
                if end is not None:
                    return float(end)
                self.tactical_wins._hard_deadline=self._hard_deadline
                if self.tactical_wins._winning_move(state,turn) is not None:
                    return -1. if turn else 1.
                king=state.king_and_counts()[0]
                moves=state.moves(turn)
                # Sample a subset, then actually score legal successors rather than
                # playing the game out with uniform random moves.
                selected=self.random.sample(moves,min(9,len(moves)))
                king_moves=[m for m in moves if m[0]==king] if not turn else []
                if king_moves:
                    selected.extend(self.random.sample(king_moves,min(3,len(king_moves))))
                best=-inf
                choice=selected[0]
                for move in selected:
                    token=state.push(move)
                    try:
                        terminal=state.terminal(not turn,seen)
                        val=fast_eval(state) if terminal is None else 160*terminal
                    finally:
                        state.pop(token)
                    val=(-val if turn else val)+self.random.uniform(-5,5)
                    if val>best:
                        best,choice=val,move
                seen.add(state.key(turn))
                undo.append(state.push(choice))
                turn=not turn
            end=state.terminal(turn,seen)
            return float(end) if end is not None else .87*tanh(fast_eval(state)/43)
        finally:
            for token in reversed(undo):
                state.pop(token)

    def _tree_sample(self,state,turn,history,root):
        seen=set(history)
        node=root
        nodes=[root]
        undo=[]
        try:
            for depth in range(18):
                self._check_time()
                end=state.terminal(turn,seen)
                if end is not None:
                    value=float(end)
                    break
                if node.todo is None:
                    node.todo=self._ordered_arms(state,turn)
                nchildren=len(node.children)
                if nchildren < min(len(node.todo),5+int(1.6*sqrt(node.visits))):
                    w,_,move=node.todo[nchildren]
                    new=Node(not turn)
                    node.children.append((move,new,w))
                    seen.add(state.key(turn));undo.append(state.push(move));nodes.append(new)
                    value=self.rollout(state,not turn,seen,depth)
                    break
                root_n=sqrt(max(1,node.visits))
                def u(row):
                    _,kid,w=row
                    mean=kid.value/kid.visits if kid.visits else 0.
                    return (-mean if turn else mean) + (1.0+0.09*max(-3,min(w,12)))*root_n/(1+kid.visits)
                move,new,_=max(node.children,key=u)
                seen.add(state.key(turn));undo.append(state.push(move));nodes.append(new)
                turn=not turn;node=new
            else:
                end=state.terminal(turn,seen)
                value=float(end) if end is not None else .87*tanh(fast_eval(state)/43)
            for node in nodes:
                node.visits+=1
                node.value+=value
        finally:
            for token in reversed(undo):
                state.pop(token)

    def choose(self,state,attack,history,hard_deadline,base,adaptive):
        now=perf_counter()
        move_deadline=min(hard_deadline,now+base)
        self._hard_deadline=move_deadline
        all_moves=state.moves(attack)
        self.last_nodes=self.last_depth=0
        self.last_score=None
        if not all_moves:
            return None
        root=Node(attack)
        history=set(history)
        best=all_moves[0]
        if move_deadline-now<.003:
            return best
        try:
            win=self._winning_move(state,attack)
            if win is not None:
                self.last_depth=1
                self.last_score=-MATE+1 if attack else MATE-1
                return win
            root.todo=self._ordered_arms(state,attack)
            best=root.todo[0][2]
            # Discard immediate losing moves only when there is a checked safe
            # alternative, including a move that draws by repetition.
            if self._winning_move(state,not attack) is not None:
                seen=history|{state.key(attack)}
                safe=[]
                for arm in root.todo:
                    self._check_time()
                    token=state.push(arm[2])
                    try:
                        end=state.terminal(not attack,seen)
                        ok=end is not None or self._winning_move(state,not attack) is None
                    finally:
                        state.pop(token)
                    if ok:
                        safe.append(arm)
                        if len(safe)==1:
                            best=arm[2]
                if safe:
                    root.todo=safe
            self._hard_deadline=move_deadline-(min(.16,.22*base) if self.hybrid else 0)
            while True:
                self._tree_sample(state,attack,history,root)
                self.last_nodes+=1
        except _Deadline:
            pass
        def strength(row):
            _,child,_=row
            return child.visits,(-1 if attack else 1)*child.value/max(1,child.visits)
        tried=sorted((row for row in root.children if row[1].visits),key=strength,reverse=True)
        if tried:
            best=tried[0][0]
            self.last_score=round(100*tried[0][1].value/tried[0][1].visits)
        if self.hybrid and tried and move_deadline-perf_counter()>.004:
            probe=self.tactical_wins
            probe._hard_deadline=move_deadline
            short=[r[0] for r in tried[:3]]
            seen=history|{state.key(attack)}
            try:
                # Each candidate faces the full reply set, not rollout samples.
                scores=[(probe._child_score(state,m,attack,2,-MATE,MATE,1,seen,0,True),i,m)
                        for i,m in enumerate(short)]
                baseline=scores[0][0]
                test=max(scores,key=lambda r:(r[0],-r[1]))
                if test[0]>=MATE-5 or baseline<=-MATE+5<test[0]:
                    best=test[2]
                self.last_depth=3
            except _Deadline:
                pass
        return best


class TacticalSearch(Search):
    def choose(self,state,attack,history,hard_deadline,base,adaptive):
        self._hard_deadline=min(hard_deadline,perf_counter()+min(.22,.30*base))
        self.last_depth=self.last_nodes=0
        self.last_score=None
        moves=state.moves(attack)
        if not moves:
            return None
        best=moves[0]
        bestscore=-inf
        king=state.king_and_counts()[0]
        moves.sort(key=lambda m:prior(state,attack,m,king),reverse=True)
        history=set(history)|{state.key(attack)}
        try:
            win=self._winning_move(state,attack)
            if win is not None:
                return win
            for m in moves:
                self._check_time()
                token=state.push(m)
                try:
                    end=state.terminal(not attack,history)
                    if end is not None:
                        value=end*(-MATE if attack else MATE)
                    elif self._winning_move(state,not attack) is not None:
                        value=-MATE+2
                    else:
                        value=(-1 if attack else 1)*corridor_eval(state)
                finally:
                    state.pop(token)
                self.last_nodes+=1
                if value>bestscore:
                    bestscore,best=value,m
                self.last_depth=2
        except _Deadline:
            pass
        return best


def make_player(bot_id,stage='development'):
    config=replace(COMBINATIONS['06'],a=1,b=1,bot_id=bot_id,version=bot_id+'-r1')
    b=Bot(config)
    if bot_id in ('ab-corridor','ab-holdout'):
        if bot_id=='ab-corridor':
            b.search=Search(3,corridor_eval)
        else:
            # Locked before any development match, estimates defended king paths
            # and uses PVS/extension rather than matching AB-Corridor's search.
            b.search=Search(4,lambda s: 2*fast_eval(s)+corridor_eval(s))
    elif bot_id in ('guided-mcts','hybrid-holdout'):
        b.search=GuidedSearch(hybrid=bot_id=='hybrid-holdout')
    elif bot_id=='tactical':
        b.search=TacticalSearch(3,corridor_eval)
    else:
        raise KeyError(bot_id)
    return b
from board import State
from search import WIN_THRESHOLD

def gate_mask(cells, src, vacant=-1):
    mask=0
    for i,ray in enumerate(RAYS[src]):
        for t in ray:
            if t==vacant or cells[t]==X:continue
            if cells[t]!=EMPTY:break
            if t in EDGE:
                mask|=1<<i
                break
    return mask

def gate_counts(state):
    king=state.king_and_counts()[0]; cells=state.cells
    mouths=spread=singles=forks=width=0
    for i,ray in enumerate(RAYS[king]):
        opened=False
        for t in ray:
            p=cells[t]
            if p==X:continue
            if p!=EMPTY:break
            width+=1
            if t in EDGE:
                mouths+=1;continue
            n=gate_mask(cells,t,king).bit_count()
            singles+=n>0;forks+=n>=2;opened|=n>0
        spread+=opened
    return mouths,width,singles,forks,spread

def separate_lanes(state):
    king,na,nd=state.king_and_counts()
    e,w,s,f,p=gate_counts(state)
    return (7*(nd-8)+5*(16-na)+38*e+2*min(w,12)+5*min(s,6)
            +14*min(f,4)+5*p-3*sum(state.cells[i]==A for i in ZONE[king])-2*pressure(state.cells,king))

class ClockFront(Bot):
    def _play(self,board,attack):
        start=perf_counter();cfg=self.config
        try:
            s=State.from_board(board,fast_state=True,fast_rules=True)
            self._confirm_history(s,attack);key=s.key(attack);self._history.discard(key)
            remaining=max(0.,60.-cfg.reserve-self._spent)
            e,_,_,f,_=gate_counts(s)
            factor=1.50 if (e or f) else .9 if self._turns<4 else 1.10
            soft=min(remaining,4.,factor*remaining/max(9,25-self._turns))
            hard=start+min(remaining,5.7,soft*1.46)
            move=self.search.choose(s,attack,self._history,hard,soft,False)
            self.last_depth=self.search.last_depth;self.last_nodes=self.search.last_nodes
            self.last_score=self.search.last_score
            if move is None:raise RuntimeError('Called on terminal position')
            self._history.add(key);s.push(move);self._after_own=s
            return [list(divmod(q,9)) for q in move]
        finally:
            self._spent+=perf_counter()-start;self._turns+=1

class GateForkSearch(Search):
    def forced_escape(self,s,seen,full=False):
        self._check_time()
        e=s.terminal(False,seen)
        if e is not None:return e==1
        if self._winning_move(s,False) is not None:return True
        key=s.key(False);seen.add(key);k=s.king_and_counts()[0]
        try:
            for m in s.moves(False):
                self._check_time()
                if not full and (m[0]!=k or gate_mask(s.cells,m[1],k).bit_count()<2):continue
                t=s.push(m)
                try:
                    e=s.terminal(True,seen)
                    if e is not None:
                        if e==1:return True
                        continue
                    ak=s.key(True);seen.add(ak)
                    try:
                        for r in s.moves(True):
                            self._check_time();u=s.push(r)
                            try:
                                e=s.terminal(False,seen)
                                if e!=1 and (e is not None or self._winning_move(s,False) is None):
                                    break
                            finally:s.pop(u)
                        else:return True
                    finally:seen.remove(ak)
                finally:s.pop(t)
            return False
        finally:seen.remove(key)

    def repair(self,s,chosen,hist,deadline):
        self._hard_deadline=deadline;seen=set(hist)|{s.key(True)}
        try:
            t=s.push(chosen)
            try:bad=self.forced_escape(s,seen)
            finally:s.pop(t)
            if not bad:return chosen
            options=[]
            for m in s.moves(True):
                self._check_time()
                if m==chosen:continue
                t=s.push(m)
                try:
                    e=s.terminal(False,seen)
                    if e in (-1,0):return m
                    if e is None:
                        q=gate_counts(s)
                        if q[0]==0:options.append((q[3],self.evaluate(s),m))
                finally:s.pop(t)
            for _,__,m in sorted(options):
                t=s.push(m)
                try:
                    if not self.forced_escape(s,seen,True):return m
                finally:s.pop(t)
        except _Deadline:
            pass
        return chosen

    def choose(self,s,attack,hist,deadline,base,adaptive,**kw):
        k=s.king_and_counts()[0]
        close=min(k//9,8-k//9,k%9,8-k%9)<=2
        if not attack or base<.10 or not(close or len(hist)>19):
            return super().choose(s,attack,hist,deadline,base,adaptive,**kw)
        reserve=min(.24,.14*base)
        m=super().choose(s,attack,hist,deadline-reserve,base-reserve,adaptive,**kw)
        if m is None or self.last_score is not None and abs(self.last_score)>=WIN_THRESHOLD:return m
        return self.repair(s,m,hist,min(deadline,perf_counter()+reserve))

class SplitGate:
    def __init__(self,mode):
        core=replace(COMBINATIONS['06'],a=1,b=1)
        self.defender=Bot(core);self.defender.search=Search(3,corridor_eval)
        self.attacker=ClockFront(core) if mode in ('front','fork') else Bot(core)
        if mode=='front':self.attacker.search=Search(3,corridor_eval)
        elif mode=='fork':self.attacker.search=GateForkSearch(3,corridor_eval)
        elif mode=='lock':self.attacker.search=Search(4,separate_lanes)
        elif mode=='combine':self.attacker.search=GateForkSearch(4,separate_lanes)
        else:raise KeyError(mode)
        self.last_depth=self.last_nodes=0

    def play_attacker(self,board):
        m=self.attacker.play_attacker(board);self.last_depth=self.attacker.last_depth;self.last_nodes=self.attacker.last_nodes
        return m

    def play_defender(self,board):
        m=self.defender.play_defender(board);self.last_depth=self.defender.last_depth;self.last_nodes=self.defender.last_nodes
        return m



class Player(SplitGate):
    def __init__(self):
        super().__init__('front')
