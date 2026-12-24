"""Which second a hand-typed line is said, and one upload per recording."""

from scripts.kargin_build.assemble import mark_duplicates
from scripts.kargin_build.timing import align, build_lines, dialogue_lines, transcript_lines

EVENTS = [(3.2, "բարի օր Մորքու ջան"), (7.0, "մի րոպե եկա հիմա"), (12.9, "արի տուն գնանք ապեր"), (20.1, "բարի օր Մորքու ջան")]


def test_lines_are_placed_in_spoken_order():
    lines = ["Բարի օր, Մորքու՛ ջան", "չկա սենց բան ընդհանրապես", "Արի տուն գնա՜նք, ապեր"]
    assert align(lines, EVENTS) == {0: 3, 2: 12}          # the unheard line gets no time


def test_a_single_shared_word_is_not_evidence():
    assert align(["ապեր", "ջան ինչ եղավ երեկ էնտեղ"], EVENTS) == {}


def test_a_caption_is_used_up_by_the_line_that_matched_it():
    events = [(5, "մամ նայի ոչխարները"), (9, "հա տեսա բալես"), (14, "մամ նայի շունիկը"), (18, "տեսա բալես լավն ա")]
    lines = ["Մամ նայի ոչխարները", "Տեսա բալես", "Մամ նայի շունիկը", "Տեսա բալես լավն ա"]
    assert align(lines, events) == {0: 5, 1: 9, 2: 14, 3: 18}
    # said once, typed twice: one of them has no time, they don't share it
    assert len(align(["Մամ նայի շունիկը", "Մամ նայի շունիկը"], events[2:3])) == 1


def test_speaker_turns_and_plain_lines():
    assert dialogue_lines("-Բարև։ -Ո՞վ ես; -ոչ-ոք") == ["-Բարև։", "-Ո՞վ ես", "-ոչ-ոք"]
    assert dialogue_lines("ահա; էէհ։ արա") == ["ահա", "էէհ", "արա"]


def test_transcript_times_need_an_exact_correspondence():
    assert transcript_lines("ա\nբ", [(1.9, "ա"), (4.0, "բ")]) == [[1, "ա"], [4, "բ"]]
    assert transcript_lines("ա\nբ", [(1.9, "ա")]) is None


def test_a_sketch_without_any_timed_line_is_left_out():
    s = {"id": "x", "text": "բոլորովին ուրիշ բան այստեղ"}
    assert build_lines([s], {"x": {"timeline": EVENTS}}) == {}


def _upload(id, views, **over):
    return {"id": id, "viewCount": views, "title": f"sketch {id}", "text": "", "textCommon": "", "rolesNames": "",
            "actors": [], "languages": [], "location": "Այլ", **over}


def test_the_most_viewed_upload_stands_for_the_recording():
    a = _upload("a", 10, fanName="Ֆուտբոլ", text="գնա տուն", actors=["Մկո"], location="Տուն")
    b, c = _upload("b", 99, actors=["Հայկո"]), _upload("c", None)
    mark_duplicates([a, b, c], {"a": ["b"], "b": ["a"]})
    assert a["dupOf"] == "b" and "dupOf" not in b and "dupOf" not in c
    assert b["fanName"] == "Ֆուտբոլ"                       # one recording, one name
    # nothing known only from the hidden upload is lost
    assert b["text"] == "գնա տուն" and b["actors"] == ["Հայկո", "Մկո"] and b["location"] == "Տուն"
    assert "sketch a" in b["otherUploads"] and "otherUploads" not in c


def test_a_chain_of_uploads_has_one_representative():
    a, b, c = _upload("a", 1), _upload("b", 5), _upload("c", 9)
    mark_duplicates([a, b, c], {"a": ["b"], "b": ["a", "c"], "c": ["b"]})
    assert a["dupOf"] == b["dupOf"] == "c" and "dupOf" not in c
