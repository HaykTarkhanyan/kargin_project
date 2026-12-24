import RandomRedirect from "@/components/RandomRedirect";
import { UNIQUE } from "@/lib/data";
import { pageMetadata } from "@/lib/meta";

export const metadata = pageMetadata("Պատահական սքեթչ", "Բացիր մի պատահական Կարգին սքեթչ։", "/random/");

export default function RandomPage() { return <RandomRedirect ids={UNIQUE.filter((s) => !s.contains).map((s) => s.id)} />; }
