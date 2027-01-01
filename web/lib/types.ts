/** A track identified in the sketch's audio (Shazam, confirmed matches only). */
export interface Song {
  artist: string; title: string;
  album: string; label: string; released: string;
  /** shazam.com page for the track, "" when absent. */
  url: string;
  /** Second offsets where the track was confirmed. */
  at: number[];
}

export interface Sketch {
  id: string; videoId: string; seq: number | null; title: string;
  url: string; thumbnail: string;
  text: string; textCommon: string;
  actors: string[]; actorsRaw: string; rolesNames: string;
  location: string; languages: string[]; lighting: string;
  durationSec: number | null; viewCount: number | null; uploadDate: string;
  /** Absent on most sketches: song recognition covers only part of the archive. */
  songs?: Song[];
  /**
   * Machine transcript, deliberately separate from `text`: that is a person's
   * transcription, this is machine output with known errors. Present only where
   * it adds dialogue the curation does not already hold — for 95 sketches it is
   * the only dialogue that exists.
   */
  transcript?: Transcript;
  /** Machine-read scene metadata from the contact-sheet pass; covers all sketches. */
  visual?: Visual;
  /**
   * Semantically nearest sketches by cosine over the detailed English summaries
   * (gemini-embedding-2, DECISIONS.md #12), descending, already filtered to a
   * score worth showing. Absent on the ~410 sketches with no good match — the
   * archive simply has no twin for them, and `related()` fills from actors.
   */
  similar?: { id: string; score: number }[];
  /**
   * What fans call it, from the titles of re-uploads the audio match recognised
   * (data/fan_names.csv, DECISIONS.md #25). The official title is only a number for 598
   * of the 702. Show it through displayName(), never alone: it is not KarginTV's name.
   */
  fanName?: string;
  /**
   * A title an AI wrote from the dialogue and the picture, present only when the sketch has
   * no other name than a number (scripts/kargin_build/annotations.py). Same rule: labelled.
   */
  aiTitle?: string;
  /**
   * Which one it is, where several sketches go by the same name ("Բժշկի մոտ" eight times). Ours, not
   * the fans': shown beside the name, never as part of it (data/name_details.csv, DECISIONS.md #36).
   */
  nameDetail?: string;
  /** What only the recording's other uploads say (titles, wording). Searched, never shown. */
  otherUploads?: string;
  /** This video is several sketches in one: which, and the second each starts. */
  contains?: { id: string; start: number }[];
  /** The channel, when it is not KarginTV itself. */
  uploader?: string;
  /** Set only outside Kargin Haghordum, which is nearly everything. */
  series?: "multer" | "kaset";
  /** What it is about: 1-3 keys of lib/topics.ts, machine-tagged. */
  topics?: string[];
  /** Other fan spellings, ";"-separated. For search only. */
  alsoKnownAs?: string;
  /**
   * Set on a second upload of a recording: the id of the one to show. Lists, search and
   * counts skip these; their own pages stay, because people have linked to them.
   */
  dupOf?: string;
}

/**
 * What a vision model saw in the sketch's frames (blind: no access to the
 * curated text). English by origin; carries facts dialogue never does —
 * setting, props, animals, whether a role is played in drag.
 */
export interface Visual {
  locationFine: string;
  synopsis: string;
  physicality: "talking" | "physical" | "fight";
  /** MM:SS of the most representative frame. */
  bestFrameTs: string;
  confidence: "high" | "medium" | "low";
  characterTypes?: string[];
  keyProps?: string[];
  animals?: string[];
  vehicles?: string[];
  /** A male actor visibly playing a female character. */
  drag?: boolean;
}

/** Armenian speech recognised from the sketch's audio. */
export interface Transcript {
  text: string;
  /**
   * "batch_reupload" — we re-uploaded the audio with the language forced to
   * Armenian; "youtube_fetch" — the sketch's own page already had hy captions;
   * "gemini" — transcribed by a Gemini model (scripts/non_essential/transcribe_gemini.py);
   * "ohanasr" — Metric AI Lab's OhanASR-v1-mini (scripts/import_ohan_words.py).
   */
  source: "batch_reupload" | "youtube_fetch" | "gemini" | "ohanasr";
  events: number;
  armenianChars: number;
  /** Fraction of its sentences that the curated `text` does not already say. */
  novelty: number;
}
