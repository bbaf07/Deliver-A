// Deliver-A - serveur MVP (Node >= 18, aucune dépendance)
const http = require('http'), fs = require('fs'), path = require('path'), crypto = require('crypto');
const PORT = process.env.PORT || 3000;
const DB_FILE = process.env.DB_FILE || path.join(__dirname, 'data.json');
const SLA_MIN = Number(process.env.SLA_MIN || 60);       // livraison en moins de X minutes
const COMMISSION = Number(process.env.COMMISSION || 0.1); // part du propriétaire

const QUARTIERS = { Akwa:[4.0511,9.7003], Bonanjo:[4.0450,9.6930], Bonapriso:[4.0290,9.6980], Deido:[4.0650,9.7200],
  Bali:[4.0580,9.7100], Bepanda:[4.0700,9.7300], Makepe:[4.0830,9.7450], Bonamoussadi:[4.0900,9.7370],
  Logpom:[4.0480,9.7900], Ndokotti:[4.0560,9.7260], Kotto:[4.0780,9.7600], Logbessou:[4.0900,9.7800] };

let db = fs.existsSync(DB_FILE) ? JSON.parse(fs.readFileSync(DB_FILE, 'utf8')) : { users: [], products: [], orders: [], sessions: {}, seq: 0 };
const save = () => fs.writeFileSync(DB_FILE, JSON.stringify(db, null, 1));
const id = p => p + (++db.seq).toString(36) + crypto.randomBytes(2).toString('hex');
const hash = (pw, salt = crypto.randomBytes(8).toString('hex')) => salt + ':' + crypto.scryptSync(pw, salt, 32).toString('hex');
const checkPw = (pw, h) => { const s = h.split(':')[0]; return crypto.timingSafeEqual(Buffer.from(hash(pw, s)), Buffer.from(h)); };
const pub = u => ({ id: u.id, name: u.name, email: u.email, role: u.role, phone: u.phone, quartier: u.quartier });
if (!db.users.some(u => u.role === 'proprietaire')) {
  db.users.push({ id: id('u'), name: 'Propriétaire', email: 'admin@deliver-a.cm', role: 'proprietaire', phone: '', quartier: 'Akwa', pw: hash(process.env.ADMIN_PASSWORD || 'admin123') });
  save();
}

const send = (res, code, body) => { res.writeHead(code, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(body)); };
const fail = (code, msg) => Object.assign(new Error(msg), { code });
const body = req => new Promise((ok, ko) => { let d = ''; req.on('data', c => { d += c; if (d.length > 1e6) req.destroy(); }); req.on('end', () => { try { ok(d ? JSON.parse(d) : {}); } catch { ko(fail(400, 'JSON invalide')); } }); });
const need = (u, ...roles) => { if (!u) throw fail(401, 'Connexion requise'); if (roles.length && !roles.includes(u.role)) throw fail(403, 'Accès refusé'); return u; };

const view = o => {
  const c = o.courierId && db.users.find(u => u.id === o.courierId);
  const v = db.users.find(u => u.id === o.vendorId), b = db.users.find(u => u.id === o.buyerId);
  return { ...o, vendorName: v && v.name, buyerName: b && b.name, buyerPhone: b && b.phone, courierName: c && c.name,
    vendorPos: QUARTIERS[o.pickup], destPos: QUARTIERS[o.quartier],
    late: !o.deliveredAt && Date.now() - o.createdAt > SLA_MIN * 60000, slaMin: SLA_MIN };
};

const routes = {
  'POST /api/register': async (req, u, b) => {
    const { name, email, password, role, phone, quartier } = b;
    if (!name || !email || !password || password.length < 6) throw fail(400, 'Nom, email et mot de passe (6 car. min) requis');
    if (!['vendeur', 'acheteur', 'livreur'].includes(role)) throw fail(400, 'Rôle invalide');
    if (db.users.some(x => x.email.toLowerCase() === email.toLowerCase())) throw fail(409, 'Email déjà utilisé');
    const nu = { id: id('u'), name, email, role, phone: phone || '', quartier: QUARTIERS[quartier] ? quartier : 'Akwa', pw: hash(password) };
    db.users.push(nu); save(); return login(nu);
  },
  'POST /api/login': async (req, u, b) => {
    const x = db.users.find(x => x.email.toLowerCase() === String(b.email || '').toLowerCase());
    if (!x || !checkPw(String(b.password || ''), x.pw)) throw fail(401, 'Identifiants incorrects');
    return login(x);
  },
  'GET /api/config': async () => ({ quartiers: Object.keys(QUARTIERS), coords: QUARTIERS, slaMin: SLA_MIN, commission: COMMISSION }),
  'GET /api/me': async (req, u) => ({ user: pub(need(u)) }),
  'GET /api/products': async (req, u, b, q) => db.products.filter(p => p.active && (!q.get('vendorId') || p.vendorId === q.get('vendorId'))
      && (!q.get('q') || p.name.toLowerCase().includes(q.get('q').toLowerCase())))
    .map(p => ({ ...p, vendorName: (db.users.find(x => x.id === p.vendorId) || {}).name })),
  'GET /api/my/products': async (req, u) => db.products.filter(p => p.vendorId === need(u, 'vendeur').id),
  'POST /api/products': async (req, u, b) => {
    need(u, 'vendeur'); const price = Math.round(Number(b.price)), stock = Math.round(Number(b.stock ?? 0));
    if (!b.name || !(price > 0) || !(stock >= 0)) throw fail(400, 'Nom, prix (>0) et stock requis');
    const p = { id: id('p'), vendorId: u.id, name: String(b.name).slice(0, 80), price, stock, active: true }; db.products.push(p); save(); return p;
  },
  'PUT /api/products/:id': async (req, u, b, q, m) => {
    need(u, 'vendeur'); const p = db.products.find(p => p.id === m.id && p.vendorId === u.id); if (!p) throw fail(404, 'Produit introuvable');
    if (b.name) p.name = String(b.name).slice(0, 80);
    if (b.price !== undefined) { if (!(Number(b.price) > 0)) throw fail(400, 'Prix invalide'); p.price = Math.round(Number(b.price)); }
    if (b.stock !== undefined) { if (!(Number(b.stock) >= 0)) throw fail(400, 'Stock invalide'); p.stock = Math.round(Number(b.stock)); }
    if (b.active !== undefined) p.active = !!b.active; save(); return p;
  },
  'POST /api/orders': async (req, u, b) => {
    need(u, 'acheteur');
    const { items, quartier, address, payMethod } = b;
    if (!Array.isArray(items) || !items.length) throw fail(400, 'Panier vide');
    if (!QUARTIERS[quartier]) throw fail(400, 'Quartier de livraison invalide');
    if (!['orange_money', 'mtn_momo', 'carte'].includes(payMethod)) throw fail(400, 'Moyen de paiement invalide');
    const byVendor = {};
    for (const it of items) {
      const p = db.products.find(p => p.id === it.productId && p.active), qty = Math.round(Number(it.qty));
      if (!p || !(qty > 0)) throw fail(400, 'Article invalide'); if (p.stock < qty) throw fail(409, `Stock insuffisant : ${p.name}`);
      (byVendor[p.vendorId] ||= []).push({ p, qty });
    }
    const created = [];
    for (const [vendorId, lines] of Object.entries(byVendor)) {
      const total = lines.reduce((s, l) => s + l.p.price * l.qty, 0), vend = db.users.find(x => x.id === vendorId);
      lines.forEach(l => l.p.stock -= l.qty);
      const o = { id: id('o'), buyerId: u.id, vendorId, courierId: null, status: 'en_attente', quartier, address: String(address || '').slice(0, 200),
        pickup: vend.quartier, items: lines.map(l => ({ productId: l.p.id, name: l.p.name, price: l.p.price, qty: l.qty })), total,
        payment: { method: payMethod, ref: 'PAY-' + crypto.randomBytes(4).toString('hex').toUpperCase(), status: 'paye', paidAt: Date.now() }, // paiement simulé
        commission: Math.round(total * COMMISSION), createdAt: Date.now(), courierPos: null, history: [{ s: 'en_attente', t: Date.now() }] };
      db.orders.push(o); created.push(view(o));
    }
    save(); return created;
  },
  'GET /api/orders': async (req, u) => {
    need(u); const f = { acheteur: o => o.buyerId === u.id, vendeur: o => o.vendorId === u.id, proprietaire: () => true,
      livreur: o => o.courierId === u.id || (o.status === 'prete' && !o.courierId) }[u.role];
    return db.orders.filter(f).sort((a, b) => b.createdAt - a.createdAt).map(view);
  },
  'POST /api/orders/:id/:action': async (req, u, b, q, m) => {
    need(u); const o = db.orders.find(o => o.id === m.id); if (!o) throw fail(404, 'Commande introuvable');
    const step = (to) => { o.status = to; o.history.push({ s: to, t: Date.now() }); };
    const a = m.action;
    if (a === 'valider' && u.role === 'vendeur' && o.vendorId === u.id && o.status === 'en_attente') step('validee');
    else if (a === 'preparer' && u.role === 'vendeur' && o.vendorId === u.id && o.status === 'validee') step('prete');
    else if (a === 'refuser' && u.role === 'vendeur' && o.vendorId === u.id && o.status === 'en_attente') {
      step('annulee'); o.payment.status = 'rembourse'; o.items.forEach(i => { const p = db.products.find(p => p.id === i.productId); if (p) p.stock += i.qty; });
    }
    else if (a === 'prendre' && u.role === 'livreur' && o.status === 'prete' && !o.courierId) { o.courierId = u.id; o.courierPos = QUARTIERS[o.pickup]; step('en_livraison'); }
    else if (a === 'position' && u.role === 'livreur' && o.courierId === u.id && o.status === 'en_livraison') {
      const lat = Number(b.lat), lng = Number(b.lng); if (!isFinite(lat) || !isFinite(lng)) throw fail(400, 'Position invalide'); o.courierPos = [lat, lng];
    }
    else if (a === 'livrer' && u.role === 'livreur' && o.courierId === u.id && o.status === 'en_livraison') { o.deliveredAt = Date.now(); o.courierPos = QUARTIERS[o.quartier]; step('livree'); }
    else throw fail(409, 'Action impossible dans l\'état actuel');
    save(); return view(o);
  },
  'GET /api/stats': async (req, u) => {
    need(u, 'proprietaire'); const done = db.orders.filter(o => o.status === 'livree'), paid = db.orders.filter(o => o.payment.status === 'paye');
    const times = done.map(o => (o.deliveredAt - o.createdAt) / 60000), sum = a => a.reduce((s, x) => s + x, 0);
    return { orders: db.orders.length, delivered: done.length, inProgress: db.orders.filter(o => ['en_attente', 'validee', 'prete', 'en_livraison'].includes(o.status)).length,
      cancelled: db.orders.filter(o => o.status === 'annulee').length, lateNow: db.orders.filter(o => view(o).late).length,
      onTimeRate: done.length ? Math.round(100 * times.filter(t => t <= SLA_MIN).length / done.length) : null,
      avgMinutes: times.length ? Math.round(sum(times) / times.length * 10) / 10 : null,
      collected: sum(paid.map(o => o.total)), commission: sum(paid.map(o => o.commission)),
      users: { vendeur: db.users.filter(x => x.role === 'vendeur').length, acheteur: db.users.filter(x => x.role === 'acheteur').length, livreur: db.users.filter(x => x.role === 'livreur').length } };
  },
  'GET /api/earnings': async (req, u) => {
    need(u, 'vendeur'); const mine = db.orders.filter(o => o.vendorId === u.id && o.payment.status === 'paye');
    const gross = mine.reduce((s, o) => s + o.total, 0), fee = mine.reduce((s, o) => s + o.commission, 0);
    return { orders: mine.length, gross, commission: fee, net: gross - fee };
  },
};

function login(u) { const t = crypto.randomBytes(24).toString('hex'); db.sessions[t] = { uid: u.id, at: Date.now() }; save(); return { token: t, user: pub(u) }; }
const compiled = Object.entries(routes).map(([k, fn]) => { const [method, p] = k.split(' '); const keys = [];
  const re = new RegExp('^' + p.replace(/:(\w+)/g, (_, n) => (keys.push(n), '([^/]+)')) + '$'); return { method, re, keys, fn }; });
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.json': 'application/json' };

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  try {
    if (url.pathname.startsWith('/api/')) {
      const tok = (req.headers.authorization || '').replace('Bearer ', ''), s = db.sessions[tok];
      const user = s && db.users.find(x => x.id === s.uid);
      for (const r of compiled) { const mm = r.method === req.method && r.re.exec(url.pathname);
        if (mm) { const params = Object.fromEntries(r.keys.map((k, i) => [k, decodeURIComponent(mm[i + 1])]));
          const b = req.method === 'GET' ? {} : await body(req); return send(res, 200, await r.fn(req, user, b, url.searchParams, params)); } }
      throw fail(404, 'Route inconnue');
    }
    const f = path.join(__dirname, 'public', url.pathname === '/' ? 'index.html' : path.normalize(url.pathname).replace(/^(\.\.[/\\])+/, ''));
    if (!f.startsWith(path.join(__dirname, 'public')) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end('Not found'); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
  } catch (e) { send(res, e.code || 500, { error: e.code ? e.message : 'Erreur serveur' }); if (!e.code) console.error(e); }
});
if (require.main === module) server.listen(PORT, () => console.log(`Deliver-A sur http://localhost:${PORT}  (propriétaire : admin@deliver-a.cm)`));
module.exports = server;
