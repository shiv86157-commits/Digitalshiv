// Digital Shivv - lead handler (Netlify Function, Node 18+, no dependencies).
// Validates the enquiry, blocks spam/duplicates, then sends it by EMAIL (Resend) and WHATSAPP (Meta Cloud API).
// ALL secrets come from Netlify environment variables - nothing is stored in frontend code.
//
// Required env vars (Netlify > Site configuration > Environment variables):
//   RESEND_API_KEY            API key from resend.com (email)
//   LEAD_FROM_EMAIL           verified sender, e.g. "Digital Shivv <leads@digitalshiv.in>" (domain verified in Resend)
//   LEAD_TO_EMAIL             where leads are delivered (default: shiv86157@gmail.com)
//   WHATSAPP_TOKEN            permanent access token (Meta WhatsApp Business Cloud API)
//   WHATSAPP_PHONE_NUMBER_ID  the sending number's Phone Number ID (from Meta, not the phone number itself)
//   WHATSAPP_TO               your number with country code, digits only (default: 919354147191)
//   WHATSAPP_TEMPLATE_NAME    approved template name (needed to message you outside the 24h window)
//   WHATSAPP_TEMPLATE_LANG    template language code (default: en)
// Optional: ALLOWED_ORIGINS (comma list, default https://digitalshiv.in,https://www.digitalshiv.in)

const TO_EMAIL = process.env.LEAD_TO_EMAIL || 'shiv86157@gmail.com';
const WA_TO = (process.env.WHATSAPP_TO || '919354147191').replace(/\D/g, '');
const ORIGINS = (process.env.ALLOWED_ORIGINS || 'https://digitalshiv.in,https://www.digitalshiv.in').split(',').map(s => s.trim());
const SERVICES = ['SEO', 'Social Media Marketing', 'Website Design & Development', 'Content Marketing', 'Digital Marketing Strategy', 'Multiple Services', 'Not Sure Yet'];
const GOALS = ['', 'Get more leads', 'Increase website traffic', 'Improve Google rankings', 'Build an online presence', 'Create a new website', 'Grow my business online'];

// Best-effort memory (resets on cold start; fine for burst spam and double-clicks).
const seen = new Map();   // lead_id / content hash -> time
const hits = new Map();   // ip -> [timestamps]
const TTL = 10 * 60 * 1000;

const json = (code, body) => ({ statusCode: code, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }, body: JSON.stringify(body) });
const clean = (v, max) => String(v == null ? '' : v).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '').trim().slice(0, max);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const noHeaderInjection = s => !/[\r\n]/.test(s);

function prune(now) {
  for (const [k, t] of seen) if (now - t > TTL) seen.delete(k);
  for (const [k, a] of hits) { const f = a.filter(t => now - t < 60 * 60 * 1000); f.length ? hits.set(k, f) : hits.delete(k); }
}

async function sendEmail(l) {
  const key = process.env.RESEND_API_KEY, from = process.env.LEAD_FROM_EMAIL;
  if (!key || !from) return { channel: 'email', skipped: true };
  const rows = [['Name', l.name], ['Email', l.email], ['Phone', l.phone], ['Website', l.website || '-'], ['Service', l.service], ['Business goal', l.goal || '-'], ['Project details', l.message]];
  const html = '<div style="font-family:Segoe UI,Arial,sans-serif;max-width:620px;margin:auto;border:1px solid #e3dafa;border-radius:14px;overflow:hidden">'
    + '<div style="background:#111B4B;color:#fff;padding:18px 22px"><h2 style="margin:0;font-size:20px">New website enquiry</h2><div style="opacity:.8;font-size:13px">Digital Shivv contact form</div></div>'
    + '<table style="width:100%;border-collapse:collapse;font-size:15px;color:#2b3163">'
    + rows.map(([k, v]) => '<tr><td style="padding:11px 22px;width:150px;vertical-align:top;font-weight:600;border-top:1px solid #eee;background:#faf8ff">' + k + '</td><td style="padding:11px 22px;border-top:1px solid #eee;white-space:pre-wrap">' + esc(v) + '</td></tr>').join('')
    + '</table><div style="padding:14px 22px;font-size:12px;color:#777">Received ' + new Date().toISOString() + '</div></div>';
  const text = rows.map(([k, v]) => k + ': ' + v).join('\n');
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json', 'Idempotency-Key': 'lead-' + l.id },
    body: JSON.stringify({ from, to: [TO_EMAIL], reply_to: l.email, subject: 'New enquiry: ' + l.name + ' - ' + l.service, html, text })
  });
  if (!r.ok) throw new Error('email ' + r.status + ' ' + (await r.text()).slice(0, 200));
  return { channel: 'email', ok: true };
}

async function sendWhatsApp(l) {
  const token = process.env.WHATSAPP_TOKEN, pid = process.env.WHATSAPP_PHONE_NUMBER_ID;
  if (!token || !pid) return { channel: 'whatsapp', skipped: true };
  const tpl = process.env.WHATSAPP_TEMPLATE_NAME;
  const oneLine = s => String(s || '-').replace(/[\r\n\t]+/g, ' ').replace(/ {2,}/g, ' ').trim();
  let payload;
  if (tpl) {
    // Template body must have 7 variables in this order: {{1}} name ... {{7}} project details
    const vals = [l.name, l.email, l.phone, l.website || '-', l.service, l.goal || '-', l.message].map(v => ({ type: 'text', text: oneLine(v).slice(0, 900) }));
    payload = { messaging_product: 'whatsapp', to: WA_TO, type: 'template', template: { name: tpl, language: { code: process.env.WHATSAPP_TEMPLATE_LANG || 'en' }, components: [{ type: 'body', parameters: vals }] } };
  } else {
    // Plain text only reaches you if you messaged the business number in the last 24 hours.
    const body = 'New enquiry - Digital Shivv\n\nName: ' + l.name + '\nEmail: ' + l.email + '\nPhone: ' + l.phone + '\nWebsite: ' + (l.website || '-') + '\nService: ' + l.service + '\nGoal: ' + (l.goal || '-') + '\n\nDetails:\n' + l.message;
    payload = { messaging_product: 'whatsapp', to: WA_TO, type: 'text', text: { body: body.slice(0, 4000) } };
  }
  const r = await fetch('https://graph.facebook.com/v20.0/' + pid + '/messages', { method: 'POST', headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
  if (!r.ok) throw new Error('whatsapp ' + r.status + ' ' + (await r.text()).slice(0, 300));
  return { channel: 'whatsapp', ok: true };
}

exports.handler = async (event) => {
  if (event.httpMethod !== 'POST') return json(405, { ok: false, error: 'Method not allowed.' });
  const origin = event.headers.origin || event.headers.Origin || '';
  if (origin && !ORIGINS.includes(origin) && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin) && !/\.netlify\.app$/.test(new URL(origin).hostname)) return json(403, { ok: false, error: 'Request not allowed.' });

  let d;
  try { d = JSON.parse(event.body || '{}'); } catch (e) { return json(400, { ok: false, error: 'Invalid request.' }); }

  // Spam: honeypot filled, or form submitted faster than a human can (<3s) / stale (>6h)
  const age = Date.now() - Number(d.ts || 0);
  if (d.company_website || !(age > 3000 && age < 6 * 3600 * 1000)) return json(200, { ok: true }); // silently drop bots

  const now = Date.now(); prune(now);
  const ip = (event.headers['x-nf-client-connection-ip'] || event.headers['x-forwarded-for'] || 'x').split(',')[0].trim();
  const arr = hits.get(ip) || []; arr.push(now); hits.set(ip, arr);
  if (arr.filter(t => now - t < 10 * 60 * 1000).length > 5) return json(429, { ok: false, error: 'Too many submissions. Please try again later.' });

  const l = {
    id: clean(d.lead_id, 64).replace(/[^\w-]/g, '') || String(now),
    name: clean(d.name, 100), email: clean(d.email, 150), phone: clean(d.phone, 20),
    website: clean(d.website, 200), service: clean(d.service, 80), goal: clean(d.goal, 80), message: clean(d.message, 3000)
  };
  const digits = l.phone.replace(/\D/g, '');
  const errs = [];
  if (l.name.length < 2 || !noHeaderInjection(l.name)) errs.push('name');
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(l.email) || !noHeaderInjection(l.email)) errs.push('email');
  if (!/^[+\d\s()-]+$/.test(l.phone) || digits.length < 8 || digits.length > 15) errs.push('phone');
  if (l.website && !/^https?:\/\/[^\s]+\.[^\s]+$/i.test(l.website)) errs.push('website');
  if (!SERVICES.includes(l.service)) errs.push('service');
  if (!GOALS.includes(l.goal)) errs.push('goal');
  if (l.message.length < 5) errs.push('message');
  if ((l.message.match(/https?:\/\//gi) || []).length > 3) errs.push('message');
  if (errs.length) return json(400, { ok: false, error: 'Please check your details (' + [...new Set(errs)].join(', ') + ') and try again.' });

  // Duplicates: same lead_id (double click / retry) or identical content within 10 minutes
  const hash = [l.email.toLowerCase(), digits, l.service, l.message.toLowerCase()].join('|');
  if (seen.has(l.id) || seen.has(hash)) return json(200, { ok: true, duplicate: true });
  seen.set(l.id, now); seen.set(hash, now);

  const results = await Promise.allSettled([sendEmail(l), sendWhatsApp(l)]);
  const delivered = [], failed = [], skipped = [];
  results.forEach((r, i) => {
    const ch = i === 0 ? 'email' : 'whatsapp';
    if (r.status === 'fulfilled') (r.value.skipped ? skipped : delivered).push(ch);
    else { failed.push(ch); console.error('[lead] ' + ch + ' failed:', r.reason && r.reason.message); }
  });
  console.log('[lead] id=' + l.id + ' delivered=' + delivered + ' failed=' + failed + ' not_configured=' + skipped);

  if (delivered.length) return json(200, { ok: true }); // at least one channel got the lead
  seen.delete(l.id); seen.delete(hash);               // allow a retry
  if (skipped.length === 2) console.error('[lead] NO notification channel is configured. Set the env vars listed at the top of contact.js.');
  return json(502, { ok: false, error: 'Sorry, we could not send your message right now. Please try again, or contact us on WhatsApp at +91 93541 47191.' });
};
