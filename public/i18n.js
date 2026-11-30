/* Earth Prediction - lugha mbili / bilingual (English default, Kiswahili optional)
   Maandishi ya msingi ya app yako kwa Kiswahili. Lugha ikiwa English, kila maandishi
   yanayotokea kwenye skrini yanatafsiriwa hapa kupitia kamusi (EN) na kanuni (RE).
   Kuongeza tafsiri mpya: weka mstari kwenye EN: "Maandishi ya Kiswahili": "English text". */
var LANG = (function () { try { return localStorage.getItem("lang") === "sw" ? "sw" : "en"; } catch (e) { return "en"; } })();
var LOC = function () { return LANG === "sw" ? "sw" : "en-GB"; };

const EN = {
  // status / results
  "Inasubiri": "Pending", "Imeshinda": "Won", "Imepoteza": "Lost", "Imefutwa": "Void", "Imekamilika": "Completed",
  "Imelipwa": "Paid", "Imeshindwa": "Failed", "Imechapishwa": "Published", "Imefichwa": "Hidden",
  // dialogs & generic
  "Ghairi": "Cancel", "Sawa": "OK", "📋 Nakili": "📋 Copy", "✅ Imenakiliwa": "✅ Copied",
  "Bonyeza na ushikilie nenosiri kunakili": "Press and hold the password to copy",
  "Chagua": "Select", "Hitilafu imetokea": "Something went wrong",
  // akaunti: sheria na kufuta akaunti
  "Futa akaunti": "Delete account", "Sera ya Faragha": "Privacy Policy", "Masharti na Vigezo": "Terms & Conditions",
  "Futa akaunti yako": "Delete your account", "Futa akaunti yangu milele": "Permanently delete my account",
  "Kitendo hiki hakiwezi kurudishwa. Akaunti yako, coins zako zote, mikeka uliyofungua, historia ya malipo na arifa zitafutwa.": "This cannot be undone. Your account, all your coins, unlocked tips, payment history and alerts will be deleted.",
  "Weka nenosiri lako kuthibitisha": "Enter your password to confirm", "Nenosiri": "Password", "Akaunti imefutwa": "Account deleted",
  "Nenosiri si sahihi": "Incorrect password", "Akaunti ya Admin haiwezi kufutwa hapa": "An Admin account cannot be deleted here",
  "Una uhakika?": "Are you sure?", "Ndiyo, futa": "Yes, delete", "Rudi": "Back",
  "Kwa kujisajili unakubali": "By signing up you agree to our", "na": "and",
  // nav / offline
  "Mikeka": "Tips", "Arifa": "Alerts", "Akaunti": "Account", "Ingia": "Log in", "Toka": "Log out",
  "Huna mtandao": "You're offline", "Washa data au Wi-Fi kisha jaribu tena.": "Turn on data or Wi-Fi and try again.",
  "Jaribu tena": "Try again",
  // home
  "Inaendelea": "In progress", "Win rate · siku 30": "Win rate · 30 days", "Inaanza hivi karibuni": "Starting soon",
  "Takwimu zitaonekana mikeka ikikamilika.": "Stats will appear once tips are completed.",
  "Zimeshinda": "Won", "Zimepoteza": "Lost", "Mfululizo": "Streak", "Mikeka 10 ya mwisho": "Last 10 tips",
  "Mkeka wa leo": "Today's tip", "Mkeka mpya": "New tip", "imefungwa": "locked",
  "Fungua mkeka": "Unlock tip", "Tazama mkeka": "View tip", "Mechi": "Matches",
  "Salio Lako": "Your Balance", "Ongeza Salio": "Top up", "Mauzo yamefungwa": "Sales closed", "Imefungwa": "Locked",
  "Chaguo": "Pick", "Hali": "Status", "Fungua mkeka kamili": "Open full tip", "Mkeka": "Tip", "Bure": "Free",
  "Mechi zimefungwa": "Matches locked", "Zote": "All", "Zinasubiri": "Pending", "Zilizoshinda": "Won", "Zilizopoteza": "Lost",
  "Hakuna mikeka hapa bado.": "No tips here yet.",
  "Historia": "History",
  "App imesakinishwa": "App installed", "Unaitumia kama app kamili.": "You're using it as a full app.",
  "Sakinisha App": "Install App", "Sakinisha": "Install", "Fungua haraka kutoka Home Screen, bila kivinjari.": "Open it fast from your Home Screen, no browser needed.",
  "Bonyeza Share, kisha Add to Home Screen.": "Tap Share, then Add to Home Screen.",
  "Bonyeza menyu ya kivinjari (⋮), kisha Install app au Add to Home screen.": "Tap the browser menu (⋮), then Install app or Add to Home screen.",
  "Salio": "Balance", "Mpango": "Plan", "Lipa kwa mkeka": "Pay per tip",
  "Nunua zaidi": "Buy more", "Coins na Unlimited": "Coins and Unlimited", "Historia ya mikeka": "Tips history", "⭐ Premium": "⭐ Premium",
  "✏️ Nyingine (andika)": "✏️ Other (type it)", "Andika soko, mf. Corners Over 8.5": "Type a market, e.g. Corners Over 8.5",
  "Angalia vifurushi na bei. Ingia au jisajili ili ununue.": "See the packages and prices. Log in or sign up to buy.",
  "Unataka kununua?": "Want to buy?", "Unahitaji akaunti ili kulipia coins au Unlimited.": "You need an account to pay for coins or Unlimited.", "Inasubiri matokeo": "Awaiting result", "Pakia zaidi": "Load more",
  "Mikeka iliyokwisha kuchezwa na matokeo yake.": "Past tips and their results.",
  "Hakuna mikeka ya zamani hapa bado.": "No past tips here yet.", "Unataka mikeka ya leo?": "Want today's tips?",
  "Jisajili bure kuona na kufungua mikeka mipya.": "Sign up free to see and unlock new tips.", "CHAGUO": "PICK", "Simamia": "Manage", "Shiriki": "Share",
  "Timu A vs Timu B": "Team A vs Team B", "Soko · 1.00": "Market · 1.00", "Link imenakiliwa": "Link copied",
  // auth
  "Jisajili": "Sign up", "Jina": "Name", "Fungua akaunti": "Create account", "Nina akaunti": "I have an account",
  "Sina akaunti? Jisajili": "No account? Sign up", "Nenosiri": "Password",
  "Mikeka ya michezo kila siku. Ingia au jisajili kufungua mikeka.": "Daily sports tips. Log in or sign up to unlock tips.",
  // lock box / unlock
  "🔒 Mkeka umefungwa": "🔒 Tip locked",
  "⏱ Mauzo yamefungwa. Mkeka huu haufunguliwi tena dakika 15 kabla ya mechi ya kwanza kuanza.": "⏱ Sales closed. This tip can no longer be unlocked within 15 minutes of the first match.",
  "Ingia au jisajili ili kufungua kwa coins au Premium.": "Log in or sign up to unlock with coins or Premium.",
  "Ingia / Jisajili": "Log in / Sign up", "Bei:": "Price:", "Nunua coins": "Buy coins",
  "⭐ Au nunua Unlimited": "⭐ Or buy Unlimited", "Mkeka huu ni wa Unlimited.": "This tip is for Unlimited members.",
  "⭐ Nunua Unlimited": "⭐ Buy Unlimited", "Fungua mkeka huu?": "Unlock this tip?",
  "Utakatwa coins kufungua mkeka huu. Utauona mara moja.": "Coins will be deducted to unlock this tip. You'll see it right away.",
  "Fungua": "Unlock", "Mkeka umefunguliwa": "Tip unlocked",
  // password
  "Weka nenosiri jipya": "Set a new password", "Badilisha nenosiri": "Change password",
  "Admin amekuwekea nenosiri la muda. Weka jipya ili uendelee.": "Admin set a temporary password for you. Set a new one to continue.",
  "Nenosiri la muda": "Temporary password", "Nenosiri la sasa": "Current password", "Rudi": "Back",
  "Nenosiri jipya (herufi 8+)": "New password (8+ characters)", "Hifadhi": "Save", "Nenosiri limebadilishwa": "Password changed",
  // coins / payments
  "Malipo yamepokelewa. Coins zimeongezwa!": "Payment received. Coins added!", "Malipo hayakukamilika": "Payment did not complete",
  "Bado tunasubiri. Ukilipa, coins zitaongezwa zenyewe; fungua Coins tena baadaye.": "Still waiting. Once you pay, coins are added automatically; open Coins again later.",
  "Unlimited ·": "Unlimited ·", "Siku": "Days", "⭐ Unlimited hadi": "⭐ Unlimited until",
  "Mikeka yote bila kikomo": "All tips, no limit", "Fungua mkeka mmoja mmoja": "Unlock tips one by one",
  "Malipo": "Payment", "Chagua kifurushi": "Choose a package", "Namba ya simu ya kulipia": "Phone number to pay with",
  "⚠️ Weka namba yenye salio la kutosha. Pesa ya kulipia coins itakatwa kwenye namba hii.": "⚠️ Use a number with enough balance. The payment will be charged to this number.",
  "Mtandao": "Network", "Tambua automatically": "Detect automatically", "Lipa sasa": "Pay now",
  "Vifurushi havijawekwa bado.": "No packages set up yet.", "Maombi yako": "Your orders", "Historia ya coins": "Coin history",
  "Salio lako": "Your balance", "Umechagua:": "Selected:",
  "Angalia simu yako na uthibitishe malipo kwa PIN...": "Check your phone and confirm the payment with your PIN...",
  "Akaunti ya kawaida": "Standard account", "coins · Nunua zaidi": "coins · Buy more",
  // alerts
  "Arifa za simu hazijawashwa na Admin bado": "Push notifications haven't been enabled by Admin yet",
  "Ruhusa ya arifa imekataliwa": "Notification permission was denied",
  "Arifa za simu zimewashwa.": "Push notifications are on.",
  "Washa arifa za simu upate taarifa mkeka ukichapishwa.": "Turn on push notifications to get notified when a tip is published.",
  "Umezuia arifa kwenye kivinjari. Ziruhusu kwenye settings za tovuti.": "You've blocked notifications in the browser. Allow them in the site settings.",
  "Kwenye iPhone: bonyeza Share, chagua Add to Home Screen, kisha fungua app kutoka Home Screen ili kuwasha arifa.": "On iPhone: tap Share, choose Add to Home Screen, then open the app from the Home Screen to turn on notifications.",
  "Kivinjari hiki hakisaidii arifa za simu.": "This browser doesn't support push notifications.",
  "Washa arifa za simu": "Turn on push notifications", "Zima": "Turn off", "Mpya": "New",
  "Hakuna arifa bado.": "No alerts yet.", "Arifa zimewashwa": "Notifications on", "Arifa zimezimwa": "Notifications off",
  // admin: titles, nav, menu
  "Chati ya siku 7": "7-day chart",
  "📊 Muhtasari": "📊 Overview", "➕ Mkeka mpya": "➕ New tip", "🗂 Simamia mikeka": "🗂 Manage tips",
  "💳 Oda za malipo": "💳 Payment orders", "👥 Watumiaji": "👥 Users", "🏷 Bei na vifurushi": "🏷 Prices & packages", "📣 Tangazo": "📣 Announcement",
  "Muhtasari": "Overview", "Simamia mikeka": "Manage tips", "Oda za malipo": "Payment orders", "Watumiaji": "Users",
  "Bei na vifurushi": "Prices & packages", "Tangazo": "Announcement", "Oda": "Orders", "Bei": "Price",
  "Onyesha upya": "Refresh", "Zaidi": "More", "📣 Tangazo kwa wote": "📣 Announce to everyone",
  "🔑 Badilisha nenosiri": "🔑 Change password", "🚪 Toka": "🚪 Log out",
  // admin: stats
  "Mapato (TSh)": "Revenue (TSh)", "Premium hai": "Active Premium", "Zilizochapishwa": "Published",
  "Zinasubiri matokeo": "Awaiting results", "Oda zinasubiri": "Pending orders", "Weka matokeo": "Enter results",
  "Zinahitaji uamuzi": "Need a decision", "Hakuna": "None",
  "Oda za malipo zinasubiri": "Payment orders pending", "Mikeka inasubiri matokeo": "Tips awaiting results",
  "Draft hazijachapishwa": "Unpublished drafts", "Kila kitu kiko sawa. Hakuna kinachosubiri.": "All good. Nothing pending.",
  "💳 Oda": "💳 Orders", "🗂 Mikeka": "🗂 Tips", "Cha kufanya": "To do",
  "Mapato · siku 7 (TSh)": "Revenue · 7 days (TSh)", "Watumiaji wapya · siku 7": "New users · 7 days",
  "Mara za kuona · siku 7": "Views · 7 days", "Win rate ya jumla": "Overall win rate",
  // admin: tips
  "(nakala)": "(copy)", "Zimechapishwa": "Published", "Zimekamilika": "Completed",
  "Tafuta mkeka au timu...": "Search tip or team...", "Chapisha": "Publish", "Ficha": "Hide", "Hariri": "Edit",
  "Nakili": "Duplicate", "Hakiki": "Preview", "Futa": "Delete", "Hakuna mkeka unaolingana.": "No matching tips.",
  // admin: orders
  "Zimelipwa": "Paid", "Zimeshindwa": "Failed", "Kubali": "Approve", "Kataa": "Reject", "Hakuna oda hapa.": "No orders here.",
  // admin: users
  "Wote": "All", "Kawaida": "Regular", "Waliosimamishwa": "Suspended", "Tafuta jina au email...": "Search name or email...",
  "Simamisha": "Suspend", "Washa": "Activate", "+7 siku": "+7 days", "+30 siku": "+30 days",
  "Ondoa Premium": "Remove Premium", "Ongeza": "Add", "Toa": "Deduct", "Reset nenosiri": "Reset password",
  "Futa akaunti": "Delete account", "Hakuna mtumiaji anayelingana.": "No matching users.",
  // admin: announcements / prices
  "Kichwa cha tangazo": "Announcement title", "Ujumbe": "Message", "Tuma kwa wote": "Send to everyone",
  "Zilizotumwa": "Sent", "Hakuna bado.": "None yet.", "Tangazo limetumwa": "Announcement sent",
  "Jina (mf. Wiki 1)": "Name (e.g. 1 Week)", "Bei TSh": "Price TSh", "Inaonekana": "Visible",
  "⭐ Unlimited (siku na bei)": "⭐ Unlimited (days and price)", "Vifurushi vya coins": "Coin packages",
  "Wiki 1": "1 Week", "Mwezi 1": "1 Month", "Miezi 3": "3 Months",
  // admin: dialogs
  "Futa mkeka huu?": "Delete this tip?", "Mkeka na mechi zake zote vitafutwa. Huwezi kurudisha.": "The tip and all its matches will be deleted. This can't be undone.",
  "Weka kiasi cha coins": "Enter a coin amount", "Reset nenosiri?": "Reset password?",
  "Atapewa nenosiri jipya la muda na kutolewa kwenye vifaa vyote.": "They'll get a new temporary password and be signed out on all devices.",
  "Reset": "Reset", "Mpe mtumiaji. Atalibadilisha akiingia.": "Give it to the user. They'll change it after logging in.",
  "Nimemaliza": "Done", "Futa akaunti kabisa?": "Delete account permanently?",
  "Historia yake ya coins na malipo pia itafutwa. Huwezi kurudisha.": "Their coin and payment history will also be deleted. This can't be undone.",
  "Imehifadhiwa": "Saved", "Futa kifurushi hiki?": "Delete this package?", "Hakitaonekana tena kwa watumiaji.": "It will no longer be visible to users.",
  "Kimefutwa": "Deleted",
  // admin: tip form
  "Ondoa": "Remove", "Timu A": "Team A", "Timu B": "Team B", "Ligi": "League",
  "Muda wa kuanza (saa za Tanzania)": "Kick-off time (Tanzania time)", "Soko": "Market",
  "Chaguo (hiari, mf. 2-1 kwa Correct Score / HT-FT)": "Pick (optional, e.g. 2-1 for Correct Score / HT-FT)",
  "Tuma arifa ya mabadiliko kwa watumiaji": "Notify users about the change", "Taarifa za mkeka": "Tip details",
  "Jina la mkeka": "Tip title", "mf. Mkeka wa leo": "e.g. Today's tip", "Maelezo (hiari)": "Description (optional)",
  "Tarehe": "Date", "Bei ya coins": "Coin price", "Bei 0 = Premium pekee": "Price 0 = Premium only",
  "Mkeka bure (kila mtu anaona)": "Free tip (everyone can see it)", "+ Ongeza mechi": "+ Add match",
  "Hifadhi Draft": "Save draft", "Mkeka lazima uwe na mechi angalau moja": "A tip needs at least one match",
  // pwa
  "App imesakinishwa": "App installed", "Huna mtandao. Unatumia data iliyohifadhiwa.": "You're offline. Using saved data.",
  "Mtandao umerudi": "Back online",
  // ---- ujumbe kutoka backend / messages from the server ----
  "Hitilafu ya seva": "Server error", "Email hii imeshatumika": "This email is already registered",
  "Weka jina": "Enter your name", "Email si sahihi": "Invalid email",
  "Nenosiri liwe na herufi 8 au zaidi": "Password must be at least 8 characters",
  "Email au nenosiri si sahihi": "Incorrect email or password", "Akaunti imesimamishwa": "Account suspended",
  "Mkeka haupatikani": "Tip not found", "Mkeka huu ni wa Premium pekee": "This tip is for Premium only",
  "Coins hazitoshi. Nunua coins kwanza.": "Not enough coins. Buy coins first.",
  "Namba ya simu si sahihi (mfano 0712345678)": "Invalid phone number (e.g. 0712345678)",
  "Kifurushi hakipatikani": "Package not found",
  "Una malipo yanayosubiri. Subiri dakika chache kisha ujaribu tena.": "You have payments pending. Wait a few minutes and try again.",
  "Ombi halipatikani": "Order not found", "Webhook haijawekwa": "Webhook not configured",
  "Ongeza angalau mechi moja": "Add at least one match", "Weka jina la mkeka": "Enter a tip title",
  "Matokeo si sahihi": "Invalid result", "Mechi haipatikani": "Match not found",
  "Huwezi kujisimamisha mwenyewe": "You can't suspend yourself", "Kitendo si sahihi": "Invalid action",
  "Ombi limeshashughulikiwa au halipo": "Order already handled or doesn't exist",
  "Weka jina la kifurushi": "Enter a package name", "Kiasi si sahihi": "Invalid amount",
  "Coins haziwezi kuwa chini ya 0": "Coins can't go below 0", "Usajili si sahihi": "Invalid subscription",
  "Weka kichwa cha tangazo": "Enter an announcement title", "Nenosiri la sasa si sahihi": "Current password is incorrect",
  "Nenosiri jipya liwe na herufi 8 au zaidi": "New password must be at least 8 characters",
  "Nenosiri jipya liwe tofauti na la sasa": "New password must be different from the current one",
  "Mtumiaji hapatikani": "User not found", "Hili haliruhusiwi kwa akaunti ya Admin": "Not allowed for the Admin account",
  "Malipo hayajawekwa bado. Wasiliana na Admin.": "Payments aren't set up yet. Contact Admin.",
  "Imeshindwa kuanzisha malipo. Jaribu tena baadaye.": "Couldn't start the payment. Try again later.",
  "Saini si sahihi": "Invalid signature", "Odds ziwe kubwa kuliko 1.00": "Odds must be greater than 1.00",
  "Soko si sahihi": "Invalid market", "Weka timu zote mbili": "Enter both teams", "Bei ya coins si sahihi": "Invalid coin price",
  "Odds si sahihi": "Invalid odds", "Weka tarehe na muda wa mechi": "Enter the match date and time",
  "Endesha schema.sql kwenye Supabase kwanza (meza ya plans haipo)": "Run schema.sql in Supabase first (plans table is missing)",
  "Endesha schema.sql kwenye Supabase kwanza (safu ya lugha haipo)": "Run schema.sql in Supabase first (language column is missing)",
  "Lugha si sahihi": "Invalid language", "Ingia kwanza": "Log in first", "Huna ruhusa": "You don't have permission", "Hii ni kwa watumiaji tu": "This is for regular users only",
  "Mauzo yamefungwa": "Sales closed", "Admin": "Admin"
};

/* Kamusi ya muktadha: neno lile lile lina maana tofauti sehemu tofauti */
const CTX = [
  [".rs", { "Futa": "Void", "Subiri": "Pending", "Shinda": "Won", "Poteza": "Lost" }],
  ["nav", { "Tangazo": "Notice", "Bei": "Prices", "Mikeka": "Tips", "Simamia": "Manage" }],
  ["th", { "Mechi": "Match" }],
  [".fm", { "Mechi": "Match" }]
];

/* Kanuni za maandishi yenye namba / majina yanayobadilika */
const RE = [
  [/^Hitilafu ya seva: (.+)$/, "Server error: $1"],
  [/^Hitilafu ya seva \((.+)\)$/, "Server error ($1)"],
  [/^Baada ya dak (\d+)$/, "In $1 min"],
  [/^Baada ya saa (\d+)$/, "In $1 h"],
  [/^Mechi (\d+)$/, function (m, el) { return el && el.closest && el.closest(".fm") ? "Match " + m[1] : m[1] + (m[1] === "1" ? " match" : " matches"); }],
  [/^(\d+) mechi$/, function (m) { return m[1] + (m[1] === "1" ? " match" : " matches"); }],
  [/^(\d+) · Una$/, "$1 · You have"],
  [/^Fungua kwa coins (\d+)$/, "Unlock for $1 coins"],
  [/^Lipa TSh (.+)$/, "Pay TSh $1"],
  [/^Siku (\d+)$/, "$1 days"],
  [/^siku (\d+)$/, "$1 days"],
  [/^⭐ Unlimited siku (\d+)$/, "⭐ Unlimited $1 days"],
  [/^Premium hadi (.+)$/, "Premium until $1"],
  [/^Unlimited · (.+)$/, function (m) { return "Unlimited · " + T(m[1]); }],
  [/^Hadi (.+)$/, "Until $1"],
  [/^imesimamishwa$/, "suspended"],
  [/^alijiunga (.+)$/, "joined $1"],
  [/^\+(.+) siku 7$/, "+$1 in 7 days"],
  [/^(\d+)% ya watumiaji$/, "$1% of users"],
  [/^Imeshinda (\d+)$/, "Won $1"],
  [/^Imepoteza (\d+)$/, "Lost $1"],
  [/^Rejea: (.*)$/, "Ref: $1"],
  [/^Wenye arifa za simu: (\d+)$/, "With push enabled: $1"],
  [/^(.+) si sahihi$/, function (m) { return "Invalid " + T(m[1]).toLowerCase(); }],
  [/^Mauzo ya mkeka huu yamefungwa \(dakika (\d+) kabla ya mechi ya kwanza\)$/, "Sales for this tip are closed ($1 minutes before the first match)"],
  [/^Malipo #(\d+)$/, "Payment #$1"],
  [/^Oda #(\d+)$/, "Order #$1"],
  [/^purchase$/, "Purchase"], [/^unlock$/, "Unlock"], [/^admin$/, "Admin"]
];

/* Tafsiri kamili ya maandishi moja (bila nafasi pembeni) */
function T(s, el) {
  if (LANG !== "en" || !s) return s;
  for (let i = 0; i < CTX.length; i++) {
    const map = CTX[i][1];
    if (Object.prototype.hasOwnProperty.call(map, s) && el && el.closest && el.closest(CTX[i][0])) return map[s];
  }
  if (Object.prototype.hasOwnProperty.call(EN, s)) return EN[s];
  for (let i = 0; i < RE.length; i++) {
    const m = s.match(RE[i][0]);
    if (m) return typeof RE[i][1] === "function" ? RE[i][1](m, el) : s.replace(RE[i][0], RE[i][1]);
  }
  if (s.indexOf(" · ") > 0) { // "5 mechi · 30 Nov", "Mechi 3 · Baada ya saa 2 · imefungwa"
    const parts = s.split(" · "), out = parts.map(function (p) { return T(p, el); });
    if (out.join("") !== parts.join("")) return out.join(" · ");
  }
  return s;
}
function trText(raw, el) {
  const m = raw.match(/^(\s*)([\s\S]*?)(\s*)$/);
  if (!m[2]) return raw;
  const out = T(m[2], el);
  return out === m[2] ? raw : m[1] + out + m[3];
}
const SKIP = { SCRIPT: 1, STYLE: 1, TEXTAREA: 1 }, ATTRS = ["placeholder", "aria-label", "title", "alt"];
function trTree(root) {
  if (LANG !== "en" || !root) return;
  if (root.nodeType === 3) { const p = root.parentElement; if (p && !SKIP[p.tagName]) { const v = trText(root.data, p); if (v !== root.data) root.data = v; } return; }
  if (root.nodeType !== 1 || SKIP[root.tagName]) return;
  const els = [root].concat([].slice.call(root.querySelectorAll("[placeholder],[aria-label],[title],[alt]")));
  els.forEach(function (e) { ATTRS.forEach(function (a) { if (e.hasAttribute && e.hasAttribute(a)) { const v = e.getAttribute(a), n = trText(v, e); if (n !== v) e.setAttribute(a, n); } }); });
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) { const p = n.parentElement; if (p && !SKIP[p.tagName]) { const v = trText(n.data, p); if (v !== n.data) n.data = v; } }
}
new MutationObserver(function (muts) {
  if (LANG !== "en") return;
  muts.forEach(function (m) {
    if (m.type === "childList") m.addedNodes.forEach(trTree);
    else if (m.type === "characterData") trTree(m.target);
    else if (m.type === "attributes") { const v = m.target.getAttribute(m.attributeName); if (v) { const n = trText(v, m.target); if (n !== v) m.target.setAttribute(m.attributeName, n); } }
  });
}).observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });

function setLang(l) {
  LANG = l === "sw" ? "sw" : "en";
  try { localStorage.setItem("lang", LANG); } catch (e) {}
  document.documentElement.lang = LANG;
  const d = document.querySelector('meta[name="description"]');
  if (d) d.content = LANG === "sw" ? "Mikeka ya michezo kila siku." : "Daily sports tips.";
}
document.documentElement.lang = LANG;
