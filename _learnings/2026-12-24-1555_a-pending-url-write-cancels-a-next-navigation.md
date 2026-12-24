# A pending address-bar write cancels a Next.js navigation

**Symptom** Type a query and click a link within 180 ms: the click can do nothing. Opening a
shared `/?actor=...` could also rewrite the address to `/` first.

**Cause** Next 16 patches `history.replaceState`: a call dispatches a router action
(`ACTION_RESTORE`), and the action queue drops a navigation that is still loading when one
arrives. The home page wrote the address from an effect on a timer, so a write could land
during a navigation, and on mount it wrote the empty defaults before the address was read.

**Consequences** `SearchExperience.tsx` writes only what the visitor did (`change`), and a
document-level *capture* click listener writes anything pending before the router sees the
click. Never write the address from an effect that also runs on mount.

A test that mocks `useSearchParams` on its own cannot see this: it needs `replaceState`
spied on, and a real browser for the navigation part.
