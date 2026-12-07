"""Links shown after a quiz come only from a fixed, checked list.

Addresses guessed from topic names can be 404s, and a well-formed model link
need not lead anywhere.
"""
from backend.quiz.quiz_insights import _clean_model_insights, _practice_links

CHECKED = {
    "https://www.geeksforgeeks.org/data-structures/",
    "https://www.geeksforgeeks.org/operating-systems/",
    "https://www.geeksforgeeks.org/operating-systems/operating-systems-interview-questions/",
    "https://www.geeksforgeeks.org/dbms/",
    "https://www.geeksforgeeks.org/dbms/commonly-asked-dbms-interview-questions/",
    "https://www.geeksforgeeks.org/computer-networks/computer-network-tutorials/",
    "https://www.geeksforgeeks.org/aptitude/aptitude-questions-and-answers/",
    "https://www.indiabix.com/aptitude/questions-and-answers/",
    "https://www.indiabix.com/verbal-reasoning/questions-and-answers/",
    "https://www.indiabix.com/logical-reasoning/questions-and-answers/",
}
TOPICS = {"ds": "Data Structures", "os": "Operating Systems", "dbms": "DBMS",
          "cn": "Computer Networks", "qa": "Quantitative Aptitude", "lr": "Logical Reasoning"}


def test_every_link_is_a_checked_address_or_the_gate_notes_search():
    for tid, name in TOPICS.items():
        for advanced in (False, True):
            for link in _practice_links(tid, name, advanced=advanced):
                url = link["url"]
                assert url in CHECKED or url.startswith("https://www.geeksforgeeks.org/gate-cs-notes-gq/?q="), (tid, url)


def test_the_model_is_never_trusted_with_links():
    parsed = {"summary": "s", "focus_concepts": ["a"], "cheat_sheet": ["b"],
              "resources": [{"title": "Looks real", "url": "https://www.khanacademy.org/made-up-page"}]}
    assert _clean_model_insights(parsed)["resources"] == []
