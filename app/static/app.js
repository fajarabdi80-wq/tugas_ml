const { createApp, reactive, ref, computed, onMounted } = Vue;

const yn = [{ value: 'Yes', label: 'Ya' }, { value: 'No', label: 'Tidak' }];
const svc = [{ value: 'Yes', label: 'Ya' }, { value: 'No', label: 'Tidak' },
             { value: 'No internet service', label: 'Tidak ada internet' }];
const sel = (key, label, options) => ({ key, label, type: 'select', options });

const SERVICES = ['OnlineSecurity', 'OnlineBackup', 'DeviceProtection', 'TechSupport', 'StreamingTV', 'StreamingMovies'];

const groups = [
  { title: 'Profil pelanggan', fields: [
    sel('gender', 'Jenis kelamin', [{ value: 'Female', label: 'Perempuan' }, { value: 'Male', label: 'Laki-laki' }]),
    sel('SeniorCitizen', 'Pelanggan senior', [{ value: 0, label: 'Bukan' }, { value: 1, label: 'Ya, senior' }]),
    sel('Partner', 'Memiliki pasangan', yn),
    sel('Dependents', 'Memiliki tanggungan', yn),
  ]},
  { title: 'Layanan', fields: [
    sel('PhoneService', 'Layanan telepon', yn),
    sel('MultipleLines', 'Beberapa saluran telepon', [{ value: 'Yes', label: 'Ya' }, { value: 'No', label: 'Tidak' }, { value: 'No phone service', label: 'Tidak ada telepon' }]),
    sel('InternetService', 'Layanan internet', [{ value: 'DSL', label: 'DSL' }, { value: 'Fiber optic', label: 'Fiber optic' }, { value: 'No', label: 'Tidak berlangganan' }]),
    sel('OnlineSecurity', 'Keamanan online', svc),
    sel('OnlineBackup', 'Backup online', svc),
    sel('DeviceProtection', 'Proteksi perangkat', svc),
    sel('TechSupport', 'Dukungan teknis', svc),
    sel('StreamingTV', 'Streaming TV', svc),
    sel('StreamingMovies', 'Streaming film', svc),
  ]},
  { title: 'Kontrak dan tagihan', fields: [
    { key: 'tenure', label: 'Lama berlangganan (bulan)', type: 'number', min: 0, max: 120, step: 1 },
    sel('Contract', 'Jenis kontrak', [{ value: 'Month-to-month', label: 'Bulanan' }, { value: 'One year', label: '1 tahun' }, { value: 'Two year', label: '2 tahun' }]),
    sel('PaperlessBilling', 'Tagihan tanpa kertas', yn),
    sel('PaymentMethod', 'Metode pembayaran', [
      { value: 'Electronic check', label: 'Electronic check' }, { value: 'Mailed check', label: 'Mailed check' },
      { value: 'Bank transfer (automatic)', label: 'Transfer bank otomatis' }, { value: 'Credit card (automatic)', label: 'Kartu kredit otomatis' }]),
    { key: 'MonthlyCharges', label: 'Tagihan bulanan', type: 'number', min: 0, max: 500, step: 0.01, hint: 'Dalam dolar AS (satuan dataset)' },
    { key: 'TotalCharges', label: 'Total tagihan', type: 'number', min: 0, max: 100000, step: 0.01, hint: 'Terisi otomatis = lama x tagihan bulanan; bisa diubah' },
  ]},
];

const LABELS = {};
const VALUE_LABELS = {};
groups.forEach(g => g.fields.forEach(f => {
  LABELS[f.key] = f.label;
  if (f.options) VALUE_LABELS[f.key] = Object.fromEntries(f.options.map(o => [String(o.value), o.label]));
}));

const BASE = {
  gender: 'Female', SeniorCitizen: 0, Partner: 'No', Dependents: 'No', tenure: 12,
  PhoneService: 'Yes', MultipleLines: 'No', InternetService: 'DSL',
  OnlineSecurity: 'No', OnlineBackup: 'No', DeviceProtection: 'No', TechSupport: 'No',
  StreamingTV: 'No', StreamingMovies: 'No', Contract: 'Month-to-month', PaperlessBilling: 'Yes',
  PaymentMethod: 'Electronic check', MonthlyCharges: 50, TotalCharges: 600,
};
const PRESETS = {
  high: { ...BASE, tenure: 2, InternetService: 'Fiber optic', MonthlyCharges: 85.5, TotalCharges: 171, Contract: 'Month-to-month', PaymentMethod: 'Electronic check', OnlineSecurity: 'No', TechSupport: 'No' },
  low: { ...BASE, gender: 'Male', Partner: 'Yes', Dependents: 'Yes', tenure: 60, MultipleLines: 'Yes', InternetService: 'DSL', OnlineSecurity: 'Yes', OnlineBackup: 'Yes', DeviceProtection: 'Yes', TechSupport: 'Yes', Contract: 'Two year', PaperlessBilling: 'No', PaymentMethod: 'Bank transfer (automatic)', MonthlyCharges: 70, TotalCharges: 4200 },
  reset: { ...BASE },
};
const ADVICE = {
  tinggi: 'Saran: prioritaskan untuk dihubungi tim retensi, misalnya tawarkan kontrak 1-2 tahun atau paket layanan tambahan.',
  sedang: 'Saran: pantau pelanggan ini dan pertimbangkan penawaran ringan sebelum masa kontraknya berakhir.',
  rendah: 'Saran: belum perlu intervensi khusus; pertahankan kualitas layanan.',
};

createApp({
  setup() {
    const form = reactive({ ...BASE });
    const result = ref(null), error = ref(''), loading = ref(false), info = ref(null);
    let totalTouched = false;

    const isLocked = key =>
      (key === 'MultipleLines' && form.PhoneService === 'No') ||
      (SERVICES.includes(key) && form.InternetService === 'No');

    // Aturan ketergantungan antar-kolom (sama dengan validasi di API)
    const syncDependencies = () => {
      if (form.PhoneService === 'No') form.MultipleLines = 'No phone service';
      else if (form.MultipleLines === 'No phone service') form.MultipleLines = 'No';
      SERVICES.forEach(s => {
        if (form.InternetService === 'No') form[s] = 'No internet service';
        else if (form[s] === 'No internet service') form[s] = 'No';
      });
    };
    const syncTotal = () => {
      if (!totalTouched) form.TotalCharges = Math.round((Number(form.tenure) || 0) * (Number(form.MonthlyCharges) || 0) * 100) / 100;
    };
    const onNumberInput = key => {
      if (key === 'TotalCharges') totalTouched = true;
      else syncTotal();
    };
    Vue.watch(() => [form.PhoneService, form.InternetService], syncDependencies);

    const applyPreset = name => {
      Object.assign(form, PRESETS[name]);
      totalTouched = false; syncDependencies();     // contoh sudah konsisten: total = lama x bulanan
      result.value = null; error.value = '';
    };

    // Validasi sisi klien untuk kolom angka (API tetap memvalidasi ulang)
    const validate = () => {
      const bad = [];
      groups.forEach(g => g.fields.filter(f => f.type === 'number').forEach(f => {
        const v = form[f.key];
        if (v === '' || v === null || Number.isNaN(Number(v))) bad.push(`${f.label} wajib diisi`);
        else if (Number(v) < f.min || Number(v) > f.max) bad.push(`${f.label} harus antara ${f.min} dan ${f.max}`);
      }));
      return bad;
    };

    const submit = async () => {
      const problems = validate();
      if (problems.length) { result.value = null; error.value = problems.join('; ') + '.'; return; }
      error.value = ''; loading.value = true;
      try {
        const payload = { ...form };
        ['SeniorCitizen', 'tenure', 'MonthlyCharges', 'TotalCharges'].forEach(k => payload[k] = Number(payload[k]));
        const res = await fetch('/api/predict', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
        const data = await res.json();
        if (!res.ok) {
          const d = data.detail;
          throw new Error(Array.isArray(d) ? d.map(e => `${(e.loc || []).slice(-1)[0]}: ${e.msg.replace('Value error, ', '')}`).join(' | ') : (d || 'Permintaan gagal.'));
        }
        result.value = data;
      } catch (e) {
        result.value = null;
        error.value = e.message === 'Failed to fetch' ? 'Tidak dapat menghubungi server. Pastikan server berjalan.' : e.message;
      } finally { loading.value = false; }
    };

    const advice = computed(() => result.value ? ADVICE[result.value.risk_level] : '');
    const levelStat = computed(() => {
      const s = info.value && result.value && info.value.risk_level_stats_test[result.value.risk_level];
      return s ? Math.round(s.actual_churn_rate * 100) : null;
    });
    const maxImpact = computed(() => result.value ? Math.max(...result.value.factors.map(f => Math.abs(f.impact)), 0.0001) : 1);
    const barWidth = f => Math.max(4, Math.round(Math.abs(f.impact) / maxImpact.value * 100));
    const featureLabel = k => LABELS[k] || k;
    const valueLabel = (k, v) => (VALUE_LABELS[k] && VALUE_LABELS[k][String(v)]) || v;

    onMounted(async () => {
      try { info.value = await (await fetch('/api/model-info')).json(); } catch (_) { /* info opsional */ }
    });

    return { groups, form, result, error, loading, info, isLocked, onNumberInput, applyPreset, submit,
             advice, levelStat, barWidth, featureLabel, valueLabel };
  },
}).mount('#app');
