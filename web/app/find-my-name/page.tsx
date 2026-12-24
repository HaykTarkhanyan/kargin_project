import NameFinder from "@/components/NameFinder";
import { pageMetadata } from "@/lib/meta";

export const metadata = pageMetadata("Իմ անունը", "Որ Կարգին սքեթչներում է հնչում քո անունը։", "/find-my-name/");

export default function FindMyNamePage() { return <NameFinder />; }
