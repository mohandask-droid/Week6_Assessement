CREATE TABLE IF NOT EXISTS runs(run_id TEXT PRIMARY KEY, user_id TEXT, state TEXT);
CREATE TABLE IF NOT EXISTS pending_actions(
  id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT, action TEXT, action_input TEXT,
  status TEXT DEFAULT 'pending');
CREATE TABLE IF NOT EXISTS refunds(order_id INTEGER PRIMARY KEY, amount REAL);
CREATE TABLE IF NOT EXISTS rate_log(user_id TEXT, ts REAL);
