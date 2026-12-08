// Feedback and bug reports from the games hub.
// POST /api/feedback { type: 'feedback'|'bug', message, name?, email?, page?, game? } -> { ok: true }
// Every report is kept in Redis (newest first, last 1000). If RESEND_API_KEY and FEEDBACK_TO are set
// in Vercel, a copy is also emailed to FEEDBACK_TO, with the sender's email (if they gave one) as reply-to.

const LIST = 'games:feedback';
const LIMIT_PER_HOUR = 8;

function creds() {
  const url = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
  const token = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;
  return url && token ? { url: url.replace(/\/$/, ''), token } : null;
}
async function redis(c, commands) {
  const r = await fetch(c.url + '/pipeline', {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + c.token, 'Content-Type': 'application/json' },
    body: JSON.stringify(commands),
  });
  if (!r.ok) throw new Error('redis ' + r.status);
  return (await r.json()).map(s => s.result);
}
async function readBody(req) {
  if (req.body && typeof req.body === 'object') return req.body;
  if (typeof req.body === 'string') { try { return JSON.parse(req.body); } catch { return {}; } }
  let raw = '';
  for await (const chunk of req) { raw += chunk; if (raw.length > 12000) break; }
  try { return JSON.parse(raw); } catch { return {}; }
}
const clip = (v, n) => (typeof v === 'string' ? v.replace(/[<>]/g, '').trim().slice(0, n) : '');
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); res.status(405).json({ error: 'Method not allowed' }); return; }
  const b = await readBody(req);
  const type = b.type === 'bug' ? 'bug' : 'feedback';
  const message = clip(b.message, 4000);
  if (message.length < 3) { res.status(400).json({ error: 'Write a little more first.' }); return; }
  const email = clip(b.email, 200);
  const report = {
    type, message, name: clip(b.name, 40), email: /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) ? email : '',
    page: clip(b.page, 200), game: clip(b.game, 40), ua: clip(req.headers['user-agent'] || '', 300),
    screen: clip(b.screen, 40), at: new Date().toISOString(),
  };
  const c = creds();
  let stored = false, emailed = false;
  if (c) {
    const ip = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim() || 'unknown';
    try {
      const [n] = await redis(c, [['INCR', 'games:fb-rate:' + ip], ['EXPIRE', 'games:fb-rate:' + ip, '3600']]);
      if (n > LIMIT_PER_HOUR) { res.status(429).json({ error: "That's a lot of messages! Try again in a little while." }); return; }
      await redis(c, [['LPUSH', LIST, JSON.stringify(report)], ['LTRIM', LIST, '0', '999']]);
      stored = true;
    } catch (e) { /* fall through to email */ }
  }
  const key = process.env.RESEND_API_KEY, to = process.env.FEEDBACK_TO;
  if (key && to) {
    const subject = (type === 'bug' ? 'Bug report' : 'Feedback') + (report.game ? ' · ' + report.game : '') + (report.name ? ' from ' + report.name : '');
    const lines = [
      ['Type', type], ['From', report.name || 'Guest'], ['Email', report.email || '(not given)'], ['Game', report.game || '(hub)'],
      ['Page', report.page], ['Screen', report.screen], ['Browser', report.ua], ['Sent', report.at],
    ];
    const html = '<p style="white-space:pre-wrap;font-size:15px">' + esc(message) + '</p><hr><table style="font-size:13px;color:#555">' +
      lines.map(([k, v]) => '<tr><td style="padding-right:12px"><b>' + k + '</b></td><td>' + esc(v || '') + '</td></tr>').join('') + '</table>';
    try {
      const r = await fetch('https://api.resend.com/emails', {
        method: 'POST',
        headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          from: process.env.FEEDBACK_FROM || 'Games <onboarding@resend.dev>', to: [to], subject, html,
          ...(report.email ? { reply_to: report.email } : {}),
        }),
      });
      emailed = r.ok;
    } catch (e) { /* stored copy still counts */ }
  }
  if (!stored && !emailed) { res.status(503).json({ error: "Messages can't be sent right now. Try again later." }); return; }
  res.status(200).json({ ok: true });
};
