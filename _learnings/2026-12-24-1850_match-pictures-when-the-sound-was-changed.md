# When fans change the sound, match the pictures

**Symptom** Dozens of 60 s shorts stayed `new` in every audio comparison, also slowed down to 0.90
and 0.95, although their frames are plainly those of a sketch we have. A Russian dub of sketch
687 too.

**Cause** Audio fingerprints need the original sound. Some channels re-pitch or re-score it, and
a dub replaces it.

**What works** Slide the short's frames over frames of everything we have, as small gray
pictures, black bars trimmed (`cv2.matchTemplate`, normalised correlation). A phone crop is a
piece of the wide frame, so sliding finds it. The archive's contact sheets already hold 40
frames of every sketch, so nothing of the archive has to be decoded. A coarse pass at 12 px
height picks ten videos, a second at 40 px, three zooms, decides. Real matches: 6-8 of 8 frames
over 0.8, mean 0.94-0.97. Unrelated: 0-2 frames, mean 0.55-0.80. About 8 s per video.

**Also learned** `ffmpeg -skip_frame nokey` is ignored for the archive's VP9 files (it decodes all
frames, 25 s a video) and works for the candidates' H.264. YouTube's oEmbed calls tall videos
wide; `youtube.com/shorts/<id>` answers 200 only for tall ones.
