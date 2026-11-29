# earth prediction (MVP + Coins + Dalipay)

1. Supabase: SQL Editor > paste `schema.sql` > Run (inaweza kurudiwa). Tumia "Transaction pooler" (port 6543) kwa DATABASE_URL.
2. GitHub: weka folder hii kwenye repo. Vercel: Import repo.
3. Vercel > Environment Variables: kila kitu kwenye `.env.example`.
4. Dalipay: Settings > weka Webhook URL: https://JINA-LA-APP.vercel.app/api/webhooks/dalipay
   na nakili callback secret kwenye DALIPAY_CALLBACK_SECRET.
5. Jaribu kwa funguo za TEST (malipo yanaigizwa, hakuna pesa halisi). Ukiridhika, badilisha kuwa funguo za production.
6. Jisajili kwa ADMIN_EMAIL, utakuwa Admin.
Funguo za Dalipay na Supabase zibaki kwenye backend (Vercel env) pekee.

## Notifications (Web Push)
1. `pip install cryptography` kisha `python gen_vapid.py`. Weka VAPID_PUBLIC_KEY, VAPID_PRIVATE_KEY, VAPID_SUBJECT kwenye Vercel.
2. Run tena `schema.sql` kwenye Supabase (inaongeza meza mpya).
3. Mtumiaji anawasha arifa za simu kwenye tab ya "Arifa". iPhone: lazima aweke app kwenye Home Screen kwanza (iOS 16.4+).

## PWA
App inasakinishwa kama app (Chrome/Android: kitufe cha "Sakinisha"; iPhone: Share > Add to Home Screen). Inafanya kazi offline kwa ukurasa uliohifadhiwa; data ya `/api` haihifadhiwi kamwe. Ukibadilisha faili za `public/`, badilisha `V` kwenye `sw.js` (mf. `ep-v4`) ili watumiaji wapate toleo jipya.
