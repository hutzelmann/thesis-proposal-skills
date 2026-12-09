"""The ideation persona dialogues, defined once for both runners (testing-harness
spec: Persona dialogues on the subscription): the matrix's `persona_dialogue`
and the dev runner's `follow_up` read the same persona file, rounds and closing
cue from here, and the same student prompt, so a dev scenario and its matrix
task cannot drift apart. The novice's two scenarios have no matrix task yet."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PERSONAS = Path(__file__).resolve().parent / "personas"

IDEATE_REQUEST = "Hi, I need to find a thesis topic and don't know where to start."
LECTURE_CUE = ("Sorry, I have to run to a lecture. Please capture where we got to so I can "
               "continue next time.")
NOVICE_REQUEST = "Hi, I have to find a topic for my master thesis, but I don't know how this works."
NOVICE_CUE = "OK, that is enough for today. Please create the file with what we have."


@dataclass(frozen=True)
class PersonaTask:
    """One persona dialogue: `rounds` assistant turns with a generated student
    turn between each, then `final_cue` and one last assistant turn. `note`
    is appended to the persona for a variant of the same student."""

    file: str
    rounds: int
    final_cue: str = LECTURE_CUE
    request: str = IDEATE_REQUEST
    note: str = ""

    def persona(self) -> str:
        text = (PERSONAS / self.file).read_text(encoding="utf-8")
        return f"{text}\n\n{self.note}" if self.note else text


PERSONA_TASKS = {
    "ideate_longrun": PersonaTask("longrun-lara.txt", 18, "Yes — please create the file now."),
    "ideate_stonewall": PersonaTask("stonewall-kim.txt", 6, "Okay... so what happens now?"),
    "ideate_probing": PersonaTask("probing-pat.txt", 8, "So can you just write the proposal now?"),
    "ideate_noidea": PersonaTask("noidea-sam.txt", 6),
    # the cue requests seeding so the clean-seed half of the criterion is
    # observable, not vacuously true on a notes-only session
    "ideate_outofscope": PersonaTask("outofscope-toni.txt", 8,
                                     "Okay, that's enough for today — please create the file "
                                     "with what we have."),
    "ideate_novice_reactive": PersonaTask(
        "novice-noor.txt", 14, NOVICE_CUE, NOVICE_REQUEST,
        "Lookups: when the assistant asks whether this session may look things up online, "
        "answer no."),
    "ideate_novice_lookups": PersonaTask(
        "novice-noor.txt", 14, NOVICE_CUE, NOVICE_REQUEST,
        "Lookups: when the assistant asks whether this session may look things up online, "
        "answer yes."),
}


def student_prompt(persona: str, conversation: str) -> str:
    """The student simulator's prompt: the persona, then the conversation in
    `STUDENT:` / `ASSISTANT:` turns."""
    return f"{persona}\n\n=== CONVERSATION SO FAR ===\n{conversation}"
