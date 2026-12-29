import crypto from 'node:crypto';
import nodemailer from 'nodemailer';

const ALLOWED_HOSTS = new Set(['smtp.gmail.com']);
const ALLOWED_PORTS = new Set([465, 587]);
const EMAIL_RE = /^[^\s@\n\r]+@[^\s@\n\r]+\.[^\s@\n\r]+$/;

function sendJson(res, status, body) {
  res.statusCode = status;
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  res.end(JSON.stringify(body));
}

function isSafeString(value, maxLength) {
  return (
    typeof value === 'string' &&
    value.length > 0 &&
    value.length <= maxLength &&
    !/[\r\n]/.test(value)
  );
}

function verifySignature(payload) {
  const { to, otp, smtp, sig } = payload || {};
  if (!EMAIL_RE.test(to || '') || typeof otp !== 'string' || !/^\d{6}$/.test(otp)) {
    return false;
  }
  if (!smtp || typeof smtp !== 'object') return false;
  const { host, port, user, pass, from } = smtp;
  if (!ALLOWED_HOSTS.has(host) || !ALLOWED_PORTS.has(Number(port))) return false;
  if (!EMAIL_RE.test(user || '') || !isSafeString(pass, 256)) return false;
  if (!EMAIL_RE.test(from || '')) return false;
  if (typeof sig !== 'string' || !/^[0-9a-f]{64}$/.test(sig)) return false;

  const canonical = [
    'v1',
    to,
    otp,
    host,
    String(Number(port)),
    user,
    from,
  ].join('\n');
  const expected = crypto.createHmac('sha256', pass).update(canonical).digest();
  const provided = Buffer.from(sig, 'hex');
  return provided.length === expected.length && crypto.timingSafeEqual(provided, expected);
}

export default async function handler(req, res) {
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return sendJson(res, 405, { ok: false, error: 'method_not_allowed' });
  }

  let payload = req.body;
  if (typeof payload === 'string') {
    try {
      payload = JSON.parse(payload);
    } catch {
      return sendJson(res, 400, { ok: false, error: 'invalid_json' });
    }
  }
  if (!payload || typeof payload !== 'object') {
    return sendJson(res, 400, { ok: false, error: 'invalid_body' });
  }
  if (!verifySignature(payload)) {
    return sendJson(res, 403, { ok: false, error: 'invalid_request' });
  }

  const { to, otp, smtp } = payload;
  const transporter = nodemailer.createTransport({
    host: smtp.host,
    port: Number(smtp.port),
    secure: Number(smtp.port) === 465,
    auth: { user: smtp.user, pass: smtp.pass },
    connectionTimeout: 8000,
    greetingTimeout: 8000,
    socketTimeout: 10000,
  });

  try {
    await transporter.sendMail({
      from: smtp.from,
      to,
      subject: 'Your Nexus password reset code',
      text:
        `Your Nexus password reset code is: ${otp}\n\n` +
        'It expires in 10 minutes. If you did not request this, ' +
        'you can safely ignore this email.',
    });
    return sendJson(res, 200, { ok: true });
  } catch (err) {
    console.error('OTP relay send failed:', err?.name || 'Error', err?.code || '');
    return sendJson(res, 502, { ok: false, error: 'send_failed' });
  } finally {
    transporter.close();
  }
}
