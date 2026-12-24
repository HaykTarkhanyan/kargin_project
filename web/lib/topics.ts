/** Topic keys of scripts/extract_text_annotations.py, in the visitor's words. */
export const TOPICS: Record<string, string> = {
  family: "Ընտանիք", money: "Փող", work: "Աշխատանք", bureaucracy: "Պետական հիմնարկ", medical: "Բժիշկ",
  crime: "Հանցագործություն", transport: "Ճանապարհ", neighbors: "Հարևաններ", leisure_outing: "Հանգիստ",
  drinking: "Խմիչք", romance: "Սեր", police: "Ոստիկանություն", village: "Գյուղ", school: "Դպրոց",
  restaurant_cafe: "Ռեստորան", army: "Բանակ", shop_market: "Խանութ", wedding_funeral: "Հարսանիք և թաղում",
  party_guests: "Հյուրեր", religion: "Եկեղեցի", media_showbiz: "Հեռուստատեսություն", sports: "Սպորտ", law_court: "Դատարան",
};
export const topicLabel = (key: string): string => TOPICS[key] ?? key;
