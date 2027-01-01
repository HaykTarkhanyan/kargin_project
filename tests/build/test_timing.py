"""Which second a hand-typed line is said, and one upload per recording."""

from scripts.kargin_build.assemble import mark_duplicates
from scripts.kargin_build.timing import BLOCK_WORDS, align, build_lines, dialogue_lines, is_block, split_block, transcript_lines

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


def _heard(text, start=0.0, step=0.4, pauses=()):
    """The words of a text, 0.3 s each; a pause of 2 s after the words whose number is in pauses."""
    out, t = [], start
    for k, w in enumerate(text.split()):
        out.append((w, t, t + 0.3))
        t += step + (2 if k in pauses else 0)
    return out


def test_a_block_is_cut_where_the_typist_ended_a_sentence():
    text = "Դու պսակված ես:Հա: Ես էլ պսակված եմ: Գալիս եմ 10:30 տուն"
    lines = [x for _, x in split_block(text, _heard("դու պսակված ես հա ես էլ պսակված եմ գալիս եմ տուն"))]
    assert lines == ["Դու պսակված ես:", "Հա:", "Ես էլ պսակված եմ:", "Գալիս եմ 10:30 տուն"]


def test_a_block_without_punctuation_is_cut_at_pauses():
    text = "բարի օր ապե ոնց ես մի հատ օղի տուր"
    assert split_block(text, _heard(text, start=5, pauses=(2, 4))) == [[5, "բարի օր ապե"], [8, "ոնց ես"], [11, "մի հատ օղի տուր"]]


def test_splitting_never_changes_a_word():
    text = "ա՛յ  բալա ջան,գնա տուն ... -Չէ՞ -հա  (ծիծաղում է) վե՜րջ։։ լավ; հաջող"
    joined = "".join(x for _, x in split_block(text, _heard("բալա ջան գնա տուն չէ հա լավ հաջող", pauses=(1, 3))))
    assert joined.replace(" ", "") == text.replace(" ", "").replace(";", "")
    assert split_block(text, []) and all(at is None for at, _ in split_block(text, []))


def test_only_a_long_block_is_split_and_only_with_enough_times():
    block = " ".join(f"բառիկ{chr(0x561 + k % 30)}{chr(0x561 + k // 30)} սենց" for k in range(BLOCK_WORDS))
    assert is_block(block) and not is_block("բարի օր ապե") and not is_block("-" + " -".join(["բարև ձեզ"] * 40))
    s, words = {"id": "x", "text": block}, _heard(block, pauses=range(3, 80, 6))
    got = build_lines([s], {}, {"x": words})["x"]["text"]
    assert len(got) > 5 and [a for a, _ in got] == sorted(a for a, _ in got) and " ".join(x for _, x in got) == block
    assert build_lines([s], {}, {"x": _heard("բոլորովին ուրիշ տեքստ այստեղ")}) == {}       # another video's text stays whole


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
