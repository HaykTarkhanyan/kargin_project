# A re-cut copy splits one audio match into several weak ones

**Symptom** Uploads whose frames are identical stayed in separate clusters: three copies of
"Kaset 5 - Khorovats", two of "Kaset 2 - Galstuk", 146-229 s each, same length to a second.

**Cause** The copy rule wanted ONE stretch at 2 points a second over half the clip. Fans trim a
second here and there, each trim shifts the offset, and the match falls into 3-5 stretches.
November fixed this for candidate-vs-archive (`sketch_evidence`), not for candidate-vs-candidate.

**Consequences** `same_recording()` adds up the stretches within 15 s of the main offset. On 690
pairs with any evidence, seven more real pairs scored 1.5-10.7 points a second over 46-96% of
the shorter copy; the best false one 0.6. Whole videos are needed: in the 90 s clips two real matches
scored 1.46 and 0.77.

**Tested and wrong** That the 2.0 threshold misses many clips. Only 3 of ~580 `new` clips had a
thin but long match, and the full-length run found the two real ones anyway.
