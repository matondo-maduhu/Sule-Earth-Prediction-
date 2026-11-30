-- Supabase > SQL Editor > New query > paste > Run (inaweza kurudiwa bila madhara)
CREATE TABLE IF NOT EXISTS users (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user','admin')),
  premium_until TIMESTAMP,
  coins INT NOT NULL DEFAULT 0 CHECK (coins >= 0),
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
ALTER TABLE users ADD COLUMN IF NOT EXISTS coins INT NOT NULL DEFAULT 0;
CREATE TABLE IF NOT EXISTS tips (
  id SERIAL PRIMARY KEY,
  title TEXT NOT NULL,
  description TEXT DEFAULT '',
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','published','hidden')),
  result TEXT NOT NULL DEFAULT 'pending' CHECK (result IN ('pending','won','lost','cancelled','completed')),
  total_odds DOUBLE PRECISION NOT NULL DEFAULT 1,
  is_free BOOLEAN NOT NULL DEFAULT FALSE,
  coin_price INT NOT NULL DEFAULT 0 CHECK (coin_price >= 0),
  tip_date DATE NOT NULL DEFAULT CURRENT_DATE,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
ALTER TABLE tips ADD COLUMN IF NOT EXISTS coin_price INT NOT NULL DEFAULT 0;
CREATE TABLE IF NOT EXISTS tip_matches (
  id SERIAL PRIMARY KEY,
  tip_id INT NOT NULL REFERENCES tips(id) ON DELETE CASCADE,
  league TEXT DEFAULT '',
  team_a TEXT NOT NULL,
  team_b TEXT NOT NULL,
  kickoff TIMESTAMP NOT NULL,
  market TEXT NOT NULL,
  pick TEXT DEFAULT '',
  odds DOUBLE PRECISION NOT NULL CHECK (odds > 1),
  result TEXT NOT NULL DEFAULT 'pending' CHECK (result IN ('pending','won','lost','cancelled'))
);
CREATE TABLE IF NOT EXISTS activity (
  id SERIAL PRIMARY KEY,
  user_id INT REFERENCES users(id) ON DELETE CASCADE,
  action TEXT NOT NULL,
  tip_id INT REFERENCES tips(id) ON DELETE SET NULL,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
-- Coins
CREATE TABLE IF NOT EXISTS coin_packages (
  id SERIAL PRIMARY KEY,
  coins INT NOT NULL CHECK (coins > 0),
  price_tzs INT NOT NULL CHECK (price_tzs > 0),
  active BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE TABLE IF NOT EXISTS coin_orders (
  id SERIAL PRIMARY KEY,
  user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  coins INT NOT NULL,
  price_tzs INT NOT NULL,
  reference TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected')),
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS coin_tx (
  id SERIAL PRIMARY KEY,
  user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  amount INT NOT NULL,
  kind TEXT NOT NULL,
  tip_id INT REFERENCES tips(id) ON DELETE SET NULL,
  note TEXT DEFAULT '',
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS user_tips (
  user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  tip_id INT NOT NULL REFERENCES tips(id) ON DELETE CASCADE,
  coins_spent INT NOT NULL,
  unlocked_at TIMESTAMP NOT NULL DEFAULT NOW(),
  PRIMARY KEY (user_id, tip_id)
);
-- Vifurushi vya mfano: badilisha bei/idadi upendavyo (Table Editor > coin_packages)
INSERT INTO coin_packages(coins, price_tzs)
SELECT * FROM (VALUES (20,2000),(50,4500),(120,10000)) v
WHERE NOT EXISTS (SELECT 1 FROM coin_packages);
CREATE INDEX IF NOT EXISTS idx_tips_status ON tips(status, tip_date DESC);
CREATE INDEX IF NOT EXISTS idx_matches_tip ON tip_matches(tip_id);
-- USALAMA MUHIMU kwenye Supabase: zuia ufikiaji wa moja kwa moja kupitia API ya Supabase (anon key).
-- Backend ya Flask inaunganisha kama 'postgres' na haiathiriwi.
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE tips ENABLE ROW LEVEL SECURITY;
ALTER TABLE tip_matches ENABLE ROW LEVEL SECURITY;
ALTER TABLE activity ENABLE ROW LEVEL SECURITY;
ALTER TABLE coin_packages ENABLE ROW LEVEL SECURITY;
ALTER TABLE coin_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE coin_tx ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_tips ENABLE ROW LEVEL SECURITY;
-- Malipo ya automatic (Dalipay)
ALTER TABLE coin_orders ADD COLUMN IF NOT EXISTS external_id TEXT;
ALTER TABLE coin_orders ADD COLUMN IF NOT EXISTS gateway_uuid TEXT;
CREATE UNIQUE INDEX IF NOT EXISTS idx_orders_external ON coin_orders(external_id);
-- Notifications
ALTER TABLE users ADD COLUMN IF NOT EXISTS notif_seen_at TIMESTAMP NOT NULL DEFAULT NOW();
CREATE TABLE IF NOT EXISTS notifications (
  id SERIAL PRIMARY KEY,
  user_id INT REFERENCES users(id) ON DELETE CASCADE,   -- NULL = kwa wote
  title TEXT NOT NULL,
  body TEXT DEFAULT '',
  url TEXT DEFAULT '#/',
  kind TEXT NOT NULL DEFAULT 'info',
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS push_subscriptions (
  id SERIAL PRIMARY KEY,
  user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  endpoint TEXT UNIQUE NOT NULL,
  p256dh TEXT NOT NULL,
  auth TEXT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_notifications_created ON notifications(created_at DESC);
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE push_subscriptions ENABLE ROW LEVEL SECURITY;
-- Usimamizi wa watumiaji (reset nenosiri)
ALTER TABLE users ADD COLUMN IF NOT EXISTS must_change_pw BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE users ADD COLUMN IF NOT EXISTS token_version INT NOT NULL DEFAULT 0;

-- Vifurushi vya Unlimited (wiki / mwezi / miezi 3): Admin anaweza kubadilisha kwenye app (Admin > Bei)
CREATE TABLE IF NOT EXISTS plans (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  days INT NOT NULL CHECK (days > 0),
  price_tzs INT NOT NULL CHECK (price_tzs > 0),
  active BOOLEAN NOT NULL DEFAULT TRUE
);
ALTER TABLE plans ENABLE ROW LEVEL SECURITY;
ALTER TABLE coin_orders ADD COLUMN IF NOT EXISTS plan_days INT;
INSERT INTO plans(name, days, price_tzs)
SELECT * FROM (VALUES ('Wiki 1',7,5000),('Mwezi 1',30,15000),('Miezi 3',90,35000)) v
WHERE NOT EXISTS (SELECT 1 FROM plans);

-- Lugha ya mtumiaji (English = default, Kiswahili = sw). Mtumiaji anabadilisha kwenye Akaunti.
ALTER TABLE users ADD COLUMN IF NOT EXISTS lang TEXT NOT NULL DEFAULT 'en' CHECK (lang IN ('en','sw'));
