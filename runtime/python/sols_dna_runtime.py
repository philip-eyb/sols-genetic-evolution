# Sols DNA Runtime (reference) — standard library only
import json, re, sys, dataclasses, typing as t
@dataclasses.dataclass
class Directive: kind: str; payload: dict
@dataclasses.dataclass
class EngineState: vars: dict
class SolsGenome:
    def __init__(self, genome: dict): self.g=genome; self._compile()
    def _compile(self):
        self._markers=[]; 
        for m in self.g.get("markers", []): self._markers.append((m,[re.compile(p,re.IGNORECASE) for p in m.get("patterns", [])]))
        self._switches=[]; 
        for s in self.g.get("epigenetic_switches", []): self._switches.append((s,[re.compile(p,re.IGNORECASE) for p in s.get("patterns", [])]))
    def _eval_when(self, expr:str, state:EngineState)->bool:
        if not expr: return True
        rep=expr
        for k,v in state.vars.items(): rep=rep.replace(f"state.{k}", "True" if v else "False")
        try: return eval(rep, {"__builtins__": {}}, {"True":True,"False":False})
        except Exception: return False
    def apply(self, text:str, state:t.Optional[EngineState]=None)->dict:
        if state is None: state=EngineState(vars=dict(self.g.get("states", {})))
        directives: list[Directive]=[]; event={"text":text,"has_special_trigger":False,"trigger_response":None}
        for m,patterns in self._markers:
            for rx in patterns:
                if rx.search(text):
                    for action in m.get("actions", []):
                        op=action.get("op")
                        if op=="set_state": state.vars[action.get("name")]=bool(action.get("value")); directives.append(Directive("set_state",{"name":action.get("name"),"value":bool(action.get("value"))}))
                        elif op=="inhibit": directives.append(Directive("inhibit",{"target":action.get("target")}))
                        elif op=="prefer": directives.append(Directive("prefer",{"target":action.get("target")}))
                        elif op=="emit_text": event["has_special_trigger"]=True; event["trigger_response"]=action.get("text"); directives.append(Directive("emit_text",{"text":action.get("text")}))
        for s,patterns in self._switches:
            for rx in patterns:
                if rx.search(text):
                    for eff in s.get("effects", []):
                        op=eff.get("op")
                        if op=="adjust_trait":
                            trait_id=eff.get("id"); delta=float(eff.get("delta",0))
                            for tr in self.g.get("traits", []):
                                if tr.get("id")==trait_id:
                                    tr["weight"]=tr.get("weight",0.5)+delta
                                    if eff.get("clamp"): tr["weight"]=max(tr.get("min",0), min(tr.get("max",1), tr["weight"]))
                                    directives.append(Directive("adjust_trait",{"id":trait_id,"new_weight":tr["weight"]}))
                        elif op=="emit_directive": directives.append(Directive("directive",{"name":eff.get("directive")}))
        emitted_reply=None
        for b in self.g.get("behaviors", []):
            if self._eval_when(b.get("when",""), state):
                if event["has_special_trigger"] and b.get("id")=="default_reply_to_special_trigger":
                    emitted_reply=b.get("template","").format(user_name=self.g.get("preferences",{}).get("user_name",""),trigger_response=event["trigger_response"])
                elif b.get("id")=="close_gracefully_behavior" and state.vars.get("ending", False):
                    emitted_reply=b.get("template","").format(user_name=self.g.get("preferences",{}).get("user_name",""))
                    for inh in b.get("inhibit", []): directives.append(Directive("inhibit",{"target":inh}))
        return {"state":state.vars,"directives":[dataclasses.asdict(d) for d in directives],"reply":emitted_reply}
def _demo(genome_path:str, text:str):
    with open(genome_path,"r",encoding="utf-8") as f: g=json.load(f)
    engine=SolsGenome(g); result=engine.apply(text); print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":
    if len(sys.argv)>=3: _demo(sys.argv[1], " ".join(sys.argv[2:]))
    else: print('Usage: python sols_dna_runtime.py dna/sols_dna_v0_1.json "User message here"')
