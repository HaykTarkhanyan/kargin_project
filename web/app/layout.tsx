import type { Metadata } from "next";
import { Anton, Inter, Noto_Sans_Armenian } from "next/font/google";
import "./globals.css";
import Header from "@/components/Header";
import { UNIQUE } from "@/lib/data";
import { shareCard } from "@/lib/meta";
import { SITE_ORIGIN } from "@/lib/site";

const anton = Anton({ weight: "400", subsets: ["latin"], variable: "--font-anton" });
const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const arm = Noto_Sans_Armenian({ subsets: ["armenian"], weight: ["400", "600", "700", "800"], variable: "--font-arm" });

const TITLE = "Կարգին Արխիվ — Kargin Archive";
const DESCRIPTION = `Որոնիր ${UNIQUE.length} Կարգին սքեթչ՝ տող առ տող։`;

export const metadata: Metadata = {
  // The site is also reachable at <project>.web.app during the Firebase migration;
  // canonicals keep search engines pointed at the real domain.
  metadataBase: new URL(SITE_ORIGIN),
  alternates: { canonical: "./" },
  title: TITLE,
  description: DESCRIPTION,
  openGraph: { type: "website", siteName: "Կարգին Արխիվ", locale: "hy_AM", title: TITLE, description: DESCRIPTION, url: "/", images: [{ ...shareCard("/"), alt: TITLE }] },
  twitter: { card: "summary_large_image", title: TITLE, description: DESCRIPTION, images: [shareCard("/").url] },
};

// Apply the saved theme before paint to avoid a flash.
const THEME_INIT = `try{if(localStorage.getItem('kargin_theme')==='dark')document.documentElement.classList.add('dark')}catch(e){}`;
// A shared search opens on the home page's ready-made cards, which are not its results: hide
// them until SearchExperience has read the address (globals.css, .searching).
const SEARCH_INIT = `if(/[?&](q|actor|location|language|topic|series|sort)=/.test(location.search))document.documentElement.classList.add('searching')`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="hy" suppressHydrationWarning className={`${anton.variable} ${inter.variable} ${arm.variable}`}>
      <body>
        <script dangerouslySetInnerHTML={{ __html: `${THEME_INIT};${SEARCH_INIT}` }} />
        <Header />{children}
      </body>
    </html>
  );
}
