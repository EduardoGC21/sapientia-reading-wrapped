"""
Source-grounded narrative Reading Waves across every tracked year (2016–2026)
and the All-Time Evolution Arc for Edu's Sapientia library.

Title-first editorial design: crisp evocative wave titles + exact date bounds,
so the app filters the real matching books dynamically without verbose filler prose.
"""

from __future__ import annotations

# Each wave defines:
#   num: Roman numeral
#   title: Crisp narrative wave title
#   range: Human-readable date span
#   start: Inclusive ISO date lower bound (YYYY-MM-DD)
#   end: Inclusive ISO date upper bound (YYYY-MM-DD)
READING_WAVES: dict[str, list[dict[str, str]]] = {
    "all": [
        {
            "num": "I",
            "title": "Markets, Power & Westeros",
            "range": "2016 — 2019",
            "start": "2016-01-01",
            "end": "2019-12-31",
        },
        {
            "num": "II",
            "title": "The Philosophical Awakening",
            "range": "2020",
            "start": "2020-01-01",
            "end": "2020-12-31",
        },
        {
            "num": "III",
            "title": "World Mythologies & The Eclipse",
            "range": "2021",
            "start": "2021-01-01",
            "end": "2021-12-31",
        },
        {
            "num": "IV",
            "title": "Tragedy, Romantics & The Sublime",
            "range": "2022 — 2024",
            "start": "2022-01-01",
            "end": "2024-12-31",
        },
        {
            "num": "V",
            "title": "Empire, Cosmos & Illustrated Epics",
            "range": "2025 — 2026",
            "start": "2025-01-01",
            "end": "2026-12-31",
        },
    ],
    "2016": [
        {
            "num": "I",
            "title": "The First Volume",
            "range": "Jan 2016",
            "start": "2016-01-01",
            "end": "2016-12-31",
        },
    ],
    "2018": [
        {
            "num": "I",
            "title": "Finance, Focus & Material Worlds",
            "range": "Jan — Dec",
            "start": "2018-01-01",
            "end": "2018-12-31",
        },
    ],
    "2019": [
        {
            "num": "I",
            "title": "Capital, Democracy & Behavioral Minds",
            "range": "Jan — May",
            "start": "2019-01-01",
            "end": "2019-06-30",
        },
        {
            "num": "II",
            "title": "A Song of Ice and Fire",
            "range": "Jul — Nov",
            "start": "2019-07-01",
            "end": "2019-11-30",
        },
        {
            "num": "III",
            "title": "Dystopia & The Cosmos",
            "range": "Dec",
            "start": "2019-12-01",
            "end": "2019-12-31",
        },
    ],
    "2020": [
        {
            "num": "I",
            "title": "Systems, Information & Strategy",
            "range": "Jan — Mar",
            "start": "2020-01-01",
            "end": "2020-03-31",
        },
        {
            "num": "II",
            "title": "Epics, Polis & Antiquity",
            "range": "Apr — Jun",
            "start": "2020-04-01",
            "end": "2020-06-30",
        },
        {
            "num": "III",
            "title": "Idealism, Will & Russian Psychology",
            "range": "Jul — Sep",
            "start": "2020-07-01",
            "end": "2020-09-30",
        },
        {
            "num": "IV",
            "title": "Existentialism, Power & Greek Myth",
            "range": "Oct — Dec",
            "start": "2020-10-01",
            "end": "2020-12-31",
        },
    ],
    "2021": [
        {
            "num": "I",
            "title": "Middle-earth, Dialectic & Capital",
            "range": "Jan — Mar",
            "start": "2021-01-01",
            "end": "2021-03-31",
        },
        {
            "num": "II",
            "title": "Ontology, East & Eldritch Worlds",
            "range": "Apr — May",
            "start": "2021-04-01",
            "end": "2021-05-31",
        },
        {
            "num": "III",
            "title": "Canon, Scripture & World Myth",
            "range": "Jun — Oct",
            "start": "2021-06-01",
            "end": "2021-10-31",
        },
        {
            "num": "IV",
            "title": "Hugo & The Berserk Eclipse",
            "range": "Nov — Dec",
            "start": "2021-11-01",
            "end": "2021-12-31",
        },
    ],
    "2022": [
        {
            "num": "I",
            "title": "Tolstoy, Pessimism & Dark Tales",
            "range": "Jan — Feb",
            "start": "2022-01-01",
            "end": "2022-02-28",
        },
        {
            "num": "II",
            "title": "Tragedy, Myth & Cosmic Dread",
            "range": "Mar — May",
            "start": "2022-03-01",
            "end": "2022-05-31",
        },
        {
            "num": "III",
            "title": "Apocalypse, Stage & Lovecraft in Ink",
            "range": "Jun — Dec",
            "start": "2022-06-01",
            "end": "2022-12-31",
        },
    ],
    "2023": [
        {
            "num": "I",
            "title": "Afterlife, Byron & Russian Masters",
            "range": "Jan — May",
            "start": "2023-01-01",
            "end": "2023-05-31",
        },
        {
            "num": "II",
            "title": "Will, Vedic Cosmos & Revenge",
            "range": "Jun",
            "start": "2023-06-01",
            "end": "2023-06-30",
        },
        {
            "num": "III",
            "title": "Verse, Stage & Ancient Suns",
            "range": "Jul — Aug",
            "start": "2023-07-01",
            "end": "2023-08-31",
        },
        {
            "num": "IV",
            "title": "Faustian Lore & Arrakis",
            "range": "Oct — Dec",
            "start": "2023-10-01",
            "end": "2023-12-31",
        },
    ],
    "2024": [
        {
            "num": "I",
            "title": "Arrakis & The English Romantics",
            "range": "Jan — Jun",
            "start": "2024-01-01",
            "end": "2024-06-30",
        },
        {
            "num": "II",
            "title": "Baroque Wit, Gogol & Roman Odes",
            "range": "Jul — Sep 14",
            "start": "2024-07-01",
            "end": "2024-09-14",
        },
        {
            "num": "III",
            "title": "Goodnight Punpun & Free Will",
            "range": "Sep 16 — Dec",
            "start": "2024-09-15",
            "end": "2024-12-31",
        },
    ],
    "2025": [
        {
            "num": "I",
            "title": "Scripture, Fables & Roman Tragedies",
            "range": "Jan — Apr",
            "start": "2025-01-01",
            "end": "2025-04-30",
        },
        {
            "num": "II",
            "title": "Stoic Letters & Kafka's Labyrinth",
            "range": "Aug — Sep",
            "start": "2025-08-01",
            "end": "2025-09-30",
        },
        {
            "num": "III",
            "title": "Alexander, Weird Nature & Foundation",
            "range": "Oct — Nov",
            "start": "2025-10-01",
            "end": "2025-11-30",
        },
        {
            "num": "IV",
            "title": "Myth, Steppe & Enlightenment Wit",
            "range": "Dec",
            "start": "2025-12-01",
            "end": "2025-12-31",
        },
    ],
    "2026": [
        {
            "num": "I",
            "title": "Myth, Ink & Philosophy",
            "range": "Jan — Feb",
            "start": "2026-01-01",
            "end": "2026-02-28",
        },
        {
            "num": "II",
            "title": "Legends & The Megastructure",
            "range": "Mar — May",
            "start": "2026-03-01",
            "end": "2026-05-31",
        },
        {
            "num": "III",
            "title": "Empire, Classics & Graphic Epics",
            "range": "Jun — Sep",
            "start": "2026-06-01",
            "end": "2026-09-30",
        },
        {
            "num": "IV",
            "title": "The Hyperion Pilgrimage",
            "range": "Oct — Dec",
            "start": "2026-10-01",
            "end": "2026-12-31",
        },
    ],
}
