// Camada de dados: Firebase (Auth + Firestore) ou armazenamento local (?local=1, para testes).
import { firebaseConfig } from "./firebase-config.js";

const SDK = "https://www.gstatic.com/firebasejs/10.12.2";
const HIST_MAX = 40;

function docVazio(user) {
  return { nome: user.nome || "", email: user.email || "", testes: 0, prog: {}, hist: [] };
}

// ---------------------------------------------------------------- local
class StoreLocal {
  constructor() { this.chave = "lamina-local"; this.modo = "local"; }
  async iniciar(aoMudar) {
    this.user = { uid: "local", nome: "Estudante", email: "modo local", foto: "" };
    aoMudar(this.user);
  }
  async entrar() {}
  async sair() { localStorage.removeItem(this.chave); location.reload(); }
  _ler() {
    try { return JSON.parse(localStorage.getItem(this.chave)) || docVazio(this.user); }
    catch { return docVazio(this.user); }
  }
  _gravar(d) { try { localStorage.setItem(this.chave, JSON.stringify(d)); } catch {} }
  async carregar() { return this._ler(); }
  async salvarResposta(qid, reg) { const d = this._ler(); d.prog[qid] = reg; this._gravar(d); }
  async iniciarTeste() { const d = this._ler(); d.testes = (d.testes || 0) + 1; this._gravar(d); return d.testes; }
  async concluirTeste(resumo) { const d = this._ler(); d.hist = [resumo, ...(d.hist || [])].slice(0, HIST_MAX); this._gravar(d); }
  async outrosUsuarios() { return []; }
}

// ---------------------------------------------------------------- firebase
class StoreFirebase {
  constructor() { this.modo = "firebase"; }

  async iniciar(aoMudar) {
    const [{ initializeApp }, auth, fs] = await Promise.all([
      import(`${SDK}/firebase-app.js`),
      import(`${SDK}/firebase-auth.js`),
      import(`${SDK}/firebase-firestore.js`),
    ]);
    this.a = auth; this.f = fs;
    const app = initializeApp(firebaseConfig);
    this.auth = auth.getAuth(app);
    this.auth.languageCode = "pt";
    try {
      this.db = fs.initializeFirestore(app, {
        localCache: fs.persistentLocalCache({ tabManager: fs.persistentMultipleTabManager() }),
      });
    } catch {
      this.db = fs.getFirestore(app);
    }
    try { await auth.getRedirectResult(this.auth); } catch (e) { this.erroLogin = e; }
    auth.onAuthStateChanged(this.auth, (u) => {
      this.user = u ? { uid: u.uid, nome: u.displayName || "", email: u.email || "", foto: u.photoURL || "" } : null;
      aoMudar(this.user);
    });
  }

  async entrar() {
    const provider = new this.a.GoogleAuthProvider();
    provider.setCustomParameters({ prompt: "select_account" });
    try {
      await this.a.signInWithPopup(this.auth, provider);
    } catch (e) {
      const usarRedirect = ["auth/popup-blocked", "auth/operation-not-supported-in-this-environment", "auth/web-storage-unsupported"];
      if (usarRedirect.includes(e.code)) return this.a.signInWithRedirect(this.auth, provider);
      if (e.code === "auth/popup-closed-by-user" || e.code === "auth/cancelled-popup-request") return;
      throw e;
    }
  }

  async sair() { await this.a.signOut(this.auth); }

  _ref() { return this.f.doc(this.db, "usuarios", this.user.uid); }

  async carregar() {
    const snap = await this.f.getDoc(this._ref());
    if (snap.exists()) {
      const d = snap.data();
      return { ...docVazio(this.user), ...d, prog: d.prog || {}, hist: d.hist || [] };
    }
    const d = docVazio(this.user);
    await this.f.setDoc(this._ref(), d);
    return d;
  }

  async salvarResposta(qid, reg) {
    await this.f.setDoc(this._ref(), { prog: { [qid]: reg } }, { merge: true });
  }

  async iniciarTeste(atual) {
    const n = (atual || 0) + 1;
    await this.f.setDoc(this._ref(), { testes: n, nome: this.user.nome, email: this.user.email }, { merge: true });
    return n;
  }

  async concluirTeste(resumo, histAtual) {
    const hist = [resumo, ...(histAtual || [])].slice(0, HIST_MAX);
    await this.f.setDoc(this._ref(), { hist }, { merge: true });
  }

  // Só funciona para quem as regras permitem ler outros usuários (o pai).
  async outrosUsuarios() {
    try {
      const snap = await this.f.getDocs(this.f.collection(this.db, "usuarios"));
      return snap.docs.filter((d) => d.id !== this.user.uid).map((d) => ({ uid: d.id, ...d.data() }));
    } catch {
      return [];
    }
  }
}

export function criarStore() {
  const local = new URLSearchParams(location.search).has("local");
  return local ? new StoreLocal() : new StoreFirebase();
}
