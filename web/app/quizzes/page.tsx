import { pageMetadata } from "@/lib/meta";
import QuizGame from "@/components/QuizGame";

export const metadata = pageMetadata("Քուիզ", "Չորս մակարդակ, կադրեր ու խոսքեր. որքա՞ն լավ գիտես Կարգինը։", "/quizzes/");

export default function QuizzesPage() {
  return <QuizGame />;
}
