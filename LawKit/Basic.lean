namespace LawKit

structure Section where
  label : String
  subs : List String
  spent : Bool
  textual : Bool
  deriving Repr

structure InternalRef where
  site : String
  target : String
  targetPos : Nat
  path : String
  pathPos : Nat
  deriving Repr

structure ExternalRef where
  site : String
  act : String
  actPos : Nat
  target : String
  targetPos : Nat
  deriving Repr

structure Act where
  key : String
  title : String
  sections : List Section
  internalRefs : List InternalRef
  externalRefs : List ExternalRef
  deriving Repr

structure IndexEntry where
  key : String
  sections : List (String × Bool)
  deriving Repr

inductive FaultKind where
  | missingSection
  | missingSubdivision
  | spentTarget
  deriving DecidableEq, Repr

structure Fault where
  site : String
  target : String
  kind : FaultKind
  deriving DecidableEq, Repr

def nth? {α : Type} : List α → Nat → Option α
  | [], _ => none
  | x :: _, 0 => some x
  | _ :: xs, n + 1 => nth? xs n

def sectionAt? (sections : List Section) (label : String) (pos : Nat) : Option Section :=
  match nth? sections pos with
  | some s => if s.label == label then some s else none
  | none => none

def subdivisionMissing (s : Section) (path : String) (pos : Nat) : Bool :=
  path != "" && s.textual && nth? s.subs pos != some path

def internalFault (a : Act) (r : InternalRef) : Option Fault :=
  let target := r.target ++ r.path
  match sectionAt? a.sections r.target r.targetPos with
  | none => some ⟨r.site, target, .missingSection⟩
  | some s =>
    if s.spent then some ⟨r.site, target, .spentTarget⟩
    else if subdivisionMissing s r.path r.pathPos then some ⟨r.site, target, .missingSubdivision⟩
    else none

def internalFaults (a : Act) : List Fault :=
  a.internalRefs.filterMap (internalFault a)

def entryAt? (corpus : List IndexEntry) (key : String) (pos : Nat) : Option IndexEntry :=
  match nth? corpus pos with
  | some e => if e.key == key then some e else none
  | none => none

def externalFault (corpus : List IndexEntry) (r : ExternalRef) : Option Fault :=
  let target := r.act ++ " s." ++ r.target
  match (entryAt? corpus r.act r.actPos).bind (fun e => nth? e.sections r.targetPos) with
  | some (label, spent) =>
    if label != r.target then some ⟨r.site, target, .missingSection⟩
    else if spent then some ⟨r.site, target, .spentTarget⟩
    else none
  | none => some ⟨r.site, target, .missingSection⟩

def externalFaults (corpus : List IndexEntry) (a : Act) : List Fault :=
  a.externalRefs.filterMap (externalFault corpus)

end LawKit
