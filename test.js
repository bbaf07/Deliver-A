// Test de bout en bout du parcours complet (acheteur -> vendeur -> livreur -> propriétaire)
process.env.DB_FILE = require('path').join(require('os').tmpdir(), 'dd-test-' + Date.now() + '.json');
const assert = require('assert'), server = require('./server');
server.listen(0, async () => {
  const base = 'http://localhost:' + server.address().port + '/api';
  const call = async (m, p, b, t) => { const r = await fetch(base + p, { method: m, headers: { 'Content-Type': 'application/json', ...(t ? { Authorization: 'Bearer ' + t } : {}) }, body: b ? JSON.stringify(b) : undefined }); return { s: r.status, j: await r.json() }; };
  try {
    const reg = async (role, n) => (await call('POST', '/register', { name: n, email: n + '@t.cm', password: 'secret1', role, quartier: role === 'vendeur' ? 'Bonanjo' : 'Akwa' })).j;
    const v = await reg('vendeur', 'vend'), a = await reg('acheteur', 'ach'), l = await reg('livreur', 'liv');
    const adm = (await call('POST', '/login', { email: 'admin@deliver-a.cm', password: 'admin123' })).j;
    const p = (await call('POST', '/products', { name: 'Riz 5kg', price: 4500, stock: 10 }, v.token)).j;
    assert.equal((await call('POST', '/products', { name: 'x', price: 1, stock: 1 }, a.token)).s, 403);
    const o = (await call('POST', '/orders', { items: [{ productId: p.id, qty: 2 }], quartier: 'Deido', payMethod: 'mtn_momo' }, a.token)).j[0];
    assert.equal(o.total, 9000); assert.equal(o.status, 'en_attente');
    assert.equal((await call('POST', `/orders/${o.id}/prendre`, {}, l.token)).s, 409);   // pas encore prête
    for (const [act, tok] of [['valider', v.token], ['preparer', v.token], ['prendre', l.token]]) assert.equal((await call('POST', `/orders/${o.id}/${act}`, {}, tok)).s, 200, act);
    assert.equal((await call('POST', `/orders/${o.id}/position`, { lat: 4.06, lng: 9.71 }, l.token)).j.courierPos[0], 4.06);
    assert.deepEqual((await call('GET', '/orders', null, a.token)).j[0].courierPos, [4.06, 9.71]);  // l'acheteur voit le livreur
    assert.equal((await call('POST', `/orders/${o.id}/livrer`, {}, l.token)).j.status, 'livree');
    const s = (await call('GET', '/stats', null, adm.token)).j;
    assert.equal(s.delivered, 1); assert.equal(s.collected, 9000); assert.equal(s.commission, 900);
    assert.equal((await call('GET', '/earnings', null, v.token)).j.net, 8100);
    assert.equal((await call('GET', '/products')).j[0].stock, 8);
    const o2 = (await call('POST', '/orders', { items: [{ productId: p.id, qty: 1 }], quartier: 'Akwa', payMethod: 'carte' }, a.token)).j[0];
    await call('POST', `/orders/${o2.id}/refuser`, {}, v.token); assert.equal((await call('GET', '/products')).j[0].stock, 8);
    console.log('OK : tous les tests passent'); process.exitCode = 0;
  } catch (e) { console.error('ECHEC', e); process.exitCode = 1; }
  server.close(); require('fs').rmSync(process.env.DB_FILE, { force: true });
});
