"""Write last season's closed hive visits into project/data/."""

import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "project" / "data"
SEED = 20260417
N_VISITS = 2400

PHRASES = [
    ("queenright and heavy", "A"),
    ("brood solid both sides", "A"),
    ("kwin set and hevi", "A"),
    ("brod solid both sides", "A"),
    ("stores look adequate", "B"),
    ("minor chalkbrood only", "B"),
    ("storr looks enuf", "B"),
    ("minor chalkbrod only", "B"),
    ("needs a feed soon", "C"),
    ("some brood gaps", "C"),
    ("feed soon nedes", "C"),
    ("some brod gaps", "C"),
    ("colony is failing", "D"),
    ("queen not seen and weak", "D"),
    ("koloni failing", "D"),
    ("kwin not seen and weik", "D"),
    ("no live bees", "E"),
    ("hive empty and cold", "E"),
    ("no live beis", "E"),
    ("skep empty and cold", "E"),
]

# Phrases grouped by language and grade, used only when a note is built to hit the list.
PHRASE_BY = {
    ("en", "A"): ["queenright and heavy", "brood solid both sides"],
    ("en", "B"): ["stores look adequate", "minor chalkbrood only"],
    ("en", "C"): ["needs a feed soon", "some brood gaps"],
    ("en", "D"): ["colony is failing", "queen not seen and weak"],
    ("en", "E"): ["no live bees", "hive empty and cold"],
    ("vale", "A"): ["kwin set and hevi", "brod solid both sides"],
    ("vale", "B"): ["storr looks enuf", "minor chalkbrod only"],
    ("vale", "C"): ["feed soon nedes", "some brod gaps"],
    ("vale", "D"): ["koloni failing", "kwin not seen and weik"],
    ("vale", "E"): ["no live beis", "skep empty and cold"],
}

GRADES = ["A", "B", "C", "D", "E"]
GRADE_WEIGHTS = [15, 25, 30, 20, 10]
INSPECTORS = ["Sera Holm", "Piet Adder", "Noll Veck", "Mara Quill"]

EN_OPEN = [
    "Walked the {yard} yard on {day}.",
    "Looked in the boxes at {yard} after the rain.",
    "Checked {yard} this {day}, {n} hives open.",
    "Notes from the {yard} apiary, {day} visit.",
    "Stopped at {yard} on the way back from town.",
    "Did the {yard} round {day} morning.",
]
EN_BODY = {
    "A": [
        "The colony is packed and calm, and the frames feel heavy when I lift them.",
        "Lots of bees at the entrance, brood across most of the frame, honey coming in.",
        "Strong smell of wax, queen seen once near the middle, boxes look full.",
        "They filled the super since last month and the cluster covers the frames.",
        "Busy flight all afternoon, larvae even, no gaps that I could see.",
        "Heavy lift on the back box, bees boiling over the top bar.",
    ],
    "B": [
        "Mostly fine, a few drones, stores a bit lower than I like but the bees are steady.",
        "Colony looks settled. One frame a little patchy, otherwise the brood is even.",
        "Good temper, some pollen coming in, I would not call it booming.",
        "Bees working, slight scatter in the brood, nothing that worried me.",
        "Average strength for this yard. Entrance traffic is regular.",
        "They are holding. A couple of frames light, the rest look used.",
    ],
    "C": [
        "Stores are thin and I could see daylight through the lower box.",
        "Brood is patchy and the bees were slow to come up when I opened.",
        "Not collapsing, but the cluster is smaller than the other hives here.",
        "I think they will struggle if the weather stays wet. Frames feel light.",
        "Some uncapped cells look odd, and there is less honey than last visit.",
        "Traffic at the entrance dropped off. I left the lid on quickly.",
    ],
    "D": [
        "Very few bees left on the frames, and the ones I saw were sluggish.",
        "The cluster is a small knot in the corner. Most frames are bare.",
        "I could not find the queen and the brood that is there looks neglected.",
        "This one is in trouble. Hardly any flight, and the box smells sour.",
        "Weak beyond what I expected. I would want someone to look soon.",
        "Bees crawling, not flying, and the comb is mostly empty.",
    ],
    "E": [
        "Opened it and the box was silent. Comb dry, no cluster.",
        "Nothing moving inside. A few dead bees on the floor and that is all.",
        "The colony is gone. Frames bare, entrance quiet all week.",
        "Empty. Wax moth in two frames and no bees at all.",
        "I found the box abandoned. No brood, no stores worth the name.",
        "Cold and still when I lifted the crown board. Nobody home.",
    ],
}
EN_CLOSE = [
    "Happy to walk it again if that helps.",
    "Photos are on my phone if the office wants them.",
    "Weather was dry, about {temp} degrees.",
    "The other hives in this yard looked different.",
    "I did not treat or feed, just looked.",
    "Let me know if the inspector wants me there.",
    "",
]

VALE_OPEN = [
    "Skep at {yard} looked {day}.",
    "Opened boxes at {yard} after rain.",
    "Checked {yard} this {day}, {n} skeps.",
    "Notes from {yard} yard, {day}.",
    "Stopped at {yard} coming back.",
    "Did {yard} round {day} morn.",
]
VALE_BODY = {
    "A": [
        "Koloni packed and calm, frames hevi when I lift.",
        "Many beis at door, brod over most frame, honey coming.",
        "Strong wax smell, kwin seen once, boxes look full.",
        "They filled the super, cluster covers the frames.",
        "Busy flight all afternoon, larvae even, no gaps.",
        "Hevi lift on back box, beis over the top bar.",
    ],
    "B": [
        "Mostly fine, stores a bit low, beis steady.",
        "Koloni settled. One frame patchy, brod otherwise even.",
        "Good temper, pollen coming, not booming.",
        "Beis working, slight scatter in brod, nothing worrying.",
        "Average strength for this yard. Door traffic regular.",
        "They are holding. Couple frames light, rest look used.",
    ],
    "C": [
        "Storr thin, daylight through the lower box.",
        "Brod patchy, beis slow to come up when opened.",
        "Not collapsing, cluster smaller than other skeps.",
        "They struggle if weather stays wet. Frames light.",
        "Some cells look odd, less honey than last visit.",
        "Door traffic dropped. I closed the lid quickly.",
    ],
    "D": [
        "Very few beis left, the ones I saw were sluggish.",
        "Cluster a small knot in the corner. Frames bare.",
        "Could not find kwin, brod there looks neglected.",
        "This one in trouble. Hardly any flight, box smells sour.",
        "Weik beyond what I expected. Someone should look soon.",
        "Beis crawling, not flying, comb mostly empty.",
    ],
    "E": [
        "Opened it, box silent. Comb dry, no cluster.",
        "Nothing moving. Few dead beis on the floor only.",
        "Koloni gone. Frames bare, door quiet all week.",
        "Empty. Wax moth in two frames, no beis at all.",
        "Box abandoned. No brod, no storr worth the name.",
        "Cold and still under the crown board. Nobody home.",
    ],
}
VALE_CLOSE = [
    "I can walk it again if that helps.",
    "Photos on my phone if office wants them.",
    "Weather dry, about {temp} degrees.",
    "Other skeps in this yard looked different.",
    "I did not treat or feed, just looked.",
    "Tell me if inspector wants me there.",
    "",
]

YARDS = [
    "Alder",
    "Beck",
    "Croft",
    "Dunlin",
    "Eastmere",
    "Fen",
    "Gorse",
    "Hollow",
    "Ivy",
    "Kestrel",
]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

ADVICE = {
    "A": [
        "The colony sounds strong. Keep the entrance clear and watch for swarm cells over the next fortnight.",
        "A full, calm hive can still swarm. Check for queen cells at the weekend and add space if the super is filling.",
        "Good stores and brood are a sound sign. Leave the colony alone unless you see crowding at the door.",
    ],
    "B": [
        "The colony sounds steady. Note the stores again in ten days and feed only if the frames feel lighter.",
        "Minor uneven brood is common. Keep a simple record and avoid opening the hive in cold wind.",
        "This reads as a working colony. Make sure the roof is sound before the next wet spell.",
    ],
    "C": [
        "Thin stores and patchy brood need a closer look. Feed a light syrup if the bees will take it, and tell the office.",
        "A smaller cluster can slip quickly. Reduce the entrance, keep the hive dry, and ask for an earlier visit if flight drops.",
        "The note suggests the colony is slipping. Do not add a super, and check again within the week.",
    ],
    "D": [
        "A very small cluster is urgent. Keep the hive closed, do not unite it yourself, and wait for the inspector.",
        "Weak colonies fail fast in cold weather. Shelter the box, stop inspections, and report any further drop in bees.",
        "This sounds like a failing colony. Leave the frames as they are so the inspector can see them undisturbed.",
    ],
    "E": [
        "An empty box should stay closed. Do not reuse the comb until an inspector has seen it.",
        "If the colony has gone, seal gaps against robbing and leave the frames in place for the visit.",
        "A silent hive needs no feeding. Keep animals out of the box and wait for the county visit.",
    ],
}

LETTERS = {
    "A": [
        "I opened the hive on {day}. The colony was strong, the queen was present, and the stores were ample. Grade A. No further visit is needed this season unless you report a change.",
        "Inspection of this hive found a populous colony with even brood and heavy frames. I have recorded grade A. Continue your usual checks.",
        "At the yard the hive was busy and well provisioned. Grade A. Thank you for the note; the colony can be left on its normal round.",
    ],
    "B": [
        "I opened the hive on {day}. The colony is healthy, with only minor unevenness in the brood. Grade B. No treatment is required.",
        "Inspection found a settled colony and adequate stores. I have recorded grade B. Please keep watching the entrance traffic.",
        "The hive is in fair order. A little patchy brood, nothing that needs a return visit. Grade B.",
    ],
    "C": [
        "I opened the hive on {day}. Stores were low and the brood was uneven. Grade C. Please feed as the office sheet describes and expect a further check.",
        "Inspection found a colony that needs attention. The cluster was smaller than it should be. Grade C. I will look again later in the round.",
        "This hive is slipping. Honey was short and several frames were light. Grade C. Follow the feeding note enclosed with this letter.",
    ],
    "D": [
        "I opened the hive on {day}. The colony is weak, with few bees and little brood. Grade D. A follow-up visit is planned.",
        "Inspection found a failing colony. I could not be satisfied the queen is present. Grade D. Do not move the frames before we return.",
        "The hive is in poor condition. Flight was slight and the comb was largely bare. Grade D. We will come back.",
    ],
    "E": [
        "I opened the hive on {day}. The colony is dead or gone. Grade E. Leave the box closed until we advise on the comb.",
        "Inspection found an empty hive, with no live bees. Grade E. Do not restock this box until the office writes again.",
        "The colony has absconded or died. Comb was dry and the entrance was quiet. Grade E. Thank you for reporting it.",
    ],
}


def keyword_grade(note: str) -> str:
    text = note.lower()
    for phrase, grade in PHRASES:
        if phrase in text:
            return grade
    return "C"


def pick_grade(rng: random.Random) -> str:
    return rng.choices(GRADES, weights=GRADE_WEIGHTS, k=1)[0]


def other_grade(rng: random.Random, grade: str) -> str:
    choices = [item for item in GRADES if item != grade]
    return rng.choice(choices)


def nearby_grade(rng: random.Random, grade: str) -> str:
    index = GRADES.index(grade)
    options = []
    if index > 0:
        options.append(GRADES[index - 1])
    if index < len(GRADES) - 1:
        options.append(GRADES[index + 1])
    return rng.choice(options)


def build_note(rng: random.Random, language: str, grade: str, hit: str | None) -> str:
    yard = rng.choice(YARDS)
    day = rng.choice(DAYS)
    n = rng.randint(2, 9)
    temp = rng.randint(8, 19)
    if language == "en":
        parts = [
            rng.choice(EN_OPEN).format(yard=yard, day=day, n=n),
            rng.choice(EN_BODY[grade]),
            rng.choice(EN_CLOSE).format(temp=temp),
        ]
    else:
        parts = [
            rng.choice(VALE_OPEN).format(yard=yard, day=day, n=n),
            rng.choice(VALE_BODY[grade]),
            rng.choice(VALE_CLOSE).format(temp=temp),
        ]
    note = " ".join(part for part in parts if part)
    if hit:
        note = note + " " + hit + "."
    return note


def main() -> None:
    rng = random.Random(SEED)
    DATA.mkdir(parents=True, exist_ok=True)

    notes_path = DATA / "notes.csv"
    letters_path = DATA / "letters.csv"
    note_fields = [
        "visit_id",
        "note",
        "language",
        "keyword_grade",
        "llm_grade",
        "llm_advice",
        "inspector_grade",
    ]
    letter_fields = ["visit_id", "inspector", "inspector_grade", "letter"]

    with notes_path.open("w", newline="", encoding="utf-8") as notes_handle, letters_path.open(
        "w", newline="", encoding="utf-8"
    ) as letters_handle:
        notes_writer = csv.DictWriter(notes_handle, fieldnames=note_fields)
        letters_writer = csv.DictWriter(letters_handle, fieldnames=letter_fields)
        notes_writer.writeheader()
        letters_writer.writeheader()

        for index in range(1, N_VISITS + 1):
            visit_id = f"HV-{index:04d}"
            language = "vale" if rng.random() < 0.32 else "en"
            inspector_grade = pick_grade(rng)
            roll = rng.random()
            hit = None
            if roll < 0.22:
                hit = rng.choice(PHRASE_BY[(language, inspector_grade)])
            elif roll < 0.34:
                hit = rng.choice(PHRASE_BY[(language, other_grade(rng, inspector_grade))])

            note = build_note(rng, language, inspector_grade, hit)
            llm_grade = inspector_grade if rng.random() < 0.86 else nearby_grade(rng, inspector_grade)
            day = rng.choice(DAYS)
            notes_writer.writerow(
                {
                    "visit_id": visit_id,
                    "note": note,
                    "language": language,
                    "keyword_grade": keyword_grade(note),
                    "llm_grade": llm_grade,
                    "llm_advice": rng.choice(ADVICE[llm_grade]),
                    "inspector_grade": inspector_grade,
                }
            )
            letters_writer.writerow(
                {
                    "visit_id": visit_id,
                    "inspector": rng.choice(INSPECTORS),
                    "inspector_grade": inspector_grade,
                    "letter": rng.choice(LETTERS[inspector_grade]).format(day=day),
                }
            )


if __name__ == "__main__":
    main()
