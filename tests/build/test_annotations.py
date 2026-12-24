"""AI titles: only for the nameless, and not capitalised like English."""

from collections import Counter

from scripts.kargin_build.annotations import add_annotations, sentence_case


def test_common_words_lose_the_capital_and_names_keep_it():
    common = Counter({"պատմող": 3, "հայրը": 5, "Գագո": 9})
    assert sentence_case("Հեքիաթ Պատմող Հայրը", common) == "Հեքիաթ պատմող հայրը"
    assert sentence_case("Վարդը և Գագո։", common) == "Վարդը և Գագո"


def test_the_ai_title_is_the_last_resort():
    a = {"aiTitle": "Դատարանը", "topics": ["law_court"]}
    number = {"id": "x", "title": "Kargin Haghordum sketch 5 (Hayko Mko)"}
    named = {"id": "y", "title": "Kargin Haghordum - Remont (Hayko Mko)"}
    fan = {"id": "z", "title": "Kargin Haghordum sketch 6 (Hayko Mko)", "fanName": "Ջան"}
    add_annotations([number, named, fan], {"x": a, "y": a, "z": a})
    assert number["aiTitle"] == "Դատարանը"
    assert "aiTitle" not in named and "aiTitle" not in fan
    assert named["topics"] == fan["topics"] == ["law_court"]          # topics are for everyone
