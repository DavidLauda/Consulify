"use strict";

const byId = id => document.getElementById(id);
const labels = {oily: "Berminyak", dry: "Kering", combination: "Kombinasi", normal: "Normal"};
const slots = {cleanser: "Pembersih", treatment: "Treatment opsional", moisturizer: "Pelembap", sunscreen: "Sunscreen pagi"};
const titles = {
  start: "Kenali <em>kulitmu!</em>",
  questions: "Tentang <em>kulitmu</em>",
  busy: "Cek <em>kulitmu</em>",
  results: "Hasil <em>kulitmu</em>"
};
let mode = "simulation";
let scenario;
let currentStep = "start";
let photo;
let pending;
let analysisTimeout;
let settings;
let photoVersion = 0;

// Streamlit's component protocol. Keep a single mounted view across server reruns.
function send(type, data) {
  window.parent.postMessage({isStreamlitMessage: true, type: "streamlit:" + type, ...data}, window.location.origin);
}

function updateSource() {
  const simulation = mode === "simulation";
  byId("source").textContent = simulation ? "Simulasi" : "Model lokal";
  document.body.classList.toggle("local", !simulation);
  document.querySelectorAll(".modeNote").forEach(note => {
    const isResult = note.closest("#results");
    note.textContent = simulation
      ? "Simulasi · " + scenario + ". " + (isResult
        ? "Hasil foto memakai data contoh."
        : "Angka dan prediksi memakai data contoh. Foto hanya diperiksa kualitasnya.")
      : "Model lokal · Analisis menggunakan model yang tersedia di perangkat ini.";
  });
}

function showStep(step) {
  currentStep = step;
  Object.keys(titles).forEach(key => byId(key).hidden = step !== key);
  byId("title").innerHTML = titles[step];
  document.querySelector(".privacy").hidden = step !== "start";
  const active = step === "start" ? 0 : step === "questions" ? 1 : 2;
  document.querySelectorAll(".steps li").forEach((item, i) => {
    item.classList.toggle("done", i < active);
    if (i === active) item.setAttribute("aria-current", "step");
    else item.removeAttribute("aria-current");
    item.querySelector("span").innerHTML = i < active
      ? '<svg class="icon" aria-label="Selesai"><use href="#check"/></svg>' : String(i + 1);
  });
  byId("settings").disabled = step === "busy";
  document.querySelector("h1").focus({preventScroll: true});
  byId("page").scrollTo(0, 0);
}

function message(id, text = "") {
  const el = byId(id);
  el.hidden = !text;
  el.textContent = text;
  if (text) el.scrollIntoView({block: "nearest"});
}

function resetOutput() {
  pending = null;
  clearTimeout(analysisTimeout);
  byId("summary").replaceChildren();
  message("analysisError");
  if (settings?.reply) {
    settings.reply = null;
    send("setComponentValue", {value: {action: "clear"}, dataType: "json"});
  }
}

function setPhoto(url) {
  resetOutput();
  photo = url;
  if (url) byId("preview").src = url;
  else byId("preview").removeAttribute("src");
  byId("selected").hidden = byId("next").hidden = !url;
  byId("empty").hidden = byId("limit").hidden = !!url;
  byId("openCamera").classList.toggle("primary", !url);
  byId("openCamera").querySelector("span").textContent = url ? "Foto ulang" : "Ambil foto";
  byId("choose").querySelector("span").textContent = url ? "Ganti foto" : "Pilih foto";
  message("photoError");
}

async function selectPhoto(file) {
  if (!file) return;
  const version = ++photoVersion;
  byId("next").disabled = true;
  try {
    if (file.size > 10000000) throw Error("Foto melebihi 10 MB. Kecilkan foto atau pilih file lain.");
    if (!["image/jpeg", "image/png"].includes(file.type)) throw Error("Pilih satu file JPG atau PNG.");
    const url = await new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = () => reject(Error("Foto tidak dapat dibaca. Coba file lain."));
      reader.readAsDataURL(file);
    });
    const image = new Image();
    image.src = url;
    await image.decode().catch(() => {throw Error("Foto tidak dapat dibaca. Coba file JPG atau PNG lain.")});
    if (image.naturalWidth * image.naturalHeight > 20000000) throw Error("Gunakan foto maksimal 20 megapiksel.");
    if (Math.min(image.naturalWidth, image.naturalHeight) < 200) throw Error("Sisi terpendek foto minimal 200 piksel.");
    if (version === photoVersion) setPhoto(url);
  } catch (error) {
    if (version === photoVersion) {
      setPhoto(null);
      message("photoError", error.message);
    }
  } finally {
    if (version === photoVersion) {
      byId("next").disabled = false;
      if (photo) byId("next").focus({preventScroll: true});
    }
  }
}

byId("choose").onclick = () => byId("file").click();
byId("file").onchange = event => {
  selectPhoto(event.target.files[0]);
  event.target.value = "";
};
byId("remove").onclick = () => {
  photoVersion++;
  setPhoto(null);
  byId("openCamera").focus();
};
const drop = byId("drop");
drop.ondragover = event => {
  event.preventDefault();
  drop.classList.add("over");
};
drop.ondragleave = event => {
  if (!drop.contains(event.relatedTarget)) drop.classList.remove("over");
};
drop.ondrop = event => {
  event.preventDefault();
  drop.classList.remove("over");
  if (event.dataTransfer.files.length !== 1) return message("photoError", "Pilih satu foto saja.");
  selectPhoto(event.dataTransfer.files[0]);
};

byId("next").onclick = () => showStep("questions");
byId("back").onclick = () => showStep("start");
byId("edit").onclick = () => showStep("questions");
byId("reset").onclick = () => {
  byId("questions").reset();
  setPhoto(null);
  showStep("start");
};

function openDialog(section, heading) {
  for (const key of ["guide", "photoGuide", "options", "productDetails", "cameraPanel"]) {
    byId(key).hidden = key !== section;
  }
  byId("dialogTitle").textContent = heading;
  byId("dialog").showModal();
  byId("dialog").scrollTop = 0;
}
byId("help").onclick = () => openDialog("guide", "Cara pakai Consulify");
byId("tips").onclick = () => openDialog("photoGuide", "Tips foto yang baik");
const dialog = byId("dialog");
const cameraPreview = byId("cameraPreview");
const shutter = byId("shutter");
let cameraVersion = 0;

function stopCamera() {
  cameraVersion++;
  cameraPreview.srcObject?.getTracks().forEach(track => track.stop());
  cameraPreview.srcObject = null;
  cameraPreview.hidden = true;
  shutter.disabled = true;
}

function closeDialog() {
  if (!byId("cameraPanel").hidden) stopCamera();
  dialog.close();
}

byId("dismiss").onclick = closeDialog;
dialog.addEventListener("cancel", event => {
  event.preventDefault();
  closeDialog();
});
dialog.addEventListener("close", () => byId("productDetails").replaceChildren());
window.addEventListener("pagehide", () => {
  if (dialog.open && !byId("cameraPanel").hidden) closeDialog();
});

function showCameraError(text) {
  stopCamera();
  byId("cameraStatus").textContent = "";
  message("cameraError", text);
  shutter.hidden = true;
  byId("cameraChoose").hidden = false;
}

byId("openCamera").onclick = async () => {
  const version = ++cameraVersion;
  shutter.hidden = false;
  shutter.disabled = true;
  byId("cameraChoose").hidden = true;
  message("cameraError");
  byId("cameraStatus").textContent = "Izinkan akses kamera jika diminta oleh browser.";
  openDialog("cameraPanel", "Ambil foto wajah");

  if (!navigator.mediaDevices?.getUserMedia) {
    showCameraError("Kamera tidak tersedia di halaman ini. Kamu bisa pilih foto dari perangkat.");
    return;
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: false,
      video: {facingMode: {ideal: "user"}, width: {ideal: 1280}, height: {ideal: 960}}
    });
    if (version !== cameraVersion) {
      stream.getTracks().forEach(track => track.stop());
      return;
    }
    stream.getVideoTracks()[0].addEventListener("ended", () => {
      if (version === cameraVersion) showCameraError("Kamera terputus. Buka kamera lagi atau pilih foto dari perangkat.");
    });
    cameraPreview.srcObject = stream;
    cameraPreview.hidden = false;
    await cameraPreview.play();
    if (version !== cameraVersion) return;
    byId("cameraStatus").textContent = "Posisikan wajah di tengah, lalu tekan Jepret.";
    shutter.disabled = false;
  } catch (error) {
    if (version !== cameraVersion) return;
    showCameraError(error.name === "NotAllowedError"
      ? "Akses kamera diblokir. Cek izin di browser atau pilih foto dari perangkat."
      : "Kamera tidak bisa dibuka. Cek sambungan kamera atau pilih foto dari perangkat.");
  }
};

byId("cameraChoose").onclick = () => {
  closeDialog();
  byId("file").click();
};

shutter.onclick = () => {
  const {videoWidth, videoHeight} = cameraPreview;
  if (!videoWidth || !videoHeight || cameraPreview.readyState < HTMLMediaElement.HAVE_CURRENT_DATA) return;
  const version = cameraVersion;
  const canvas = document.createElement("canvas");
  const scale = Math.min(1, 1600 / Math.max(videoWidth, videoHeight));
  canvas.width = Math.round(videoWidth * scale);
  canvas.height = Math.round(videoHeight * scale);
  canvas.getContext("2d").drawImage(cameraPreview, 0, 0, canvas.width, canvas.height);
  shutter.disabled = true;
  canvas.toBlob(blob => {
    if (version !== cameraVersion) return;
    if (!blob) {
      showCameraError("Foto gagal diambil. Buka kamera lagi atau pilih foto dari perangkat.");
      return;
    }
    closeDialog();
    selectPhoto(new File([blob], "kamera.jpg", {type: "image/jpeg"}));
  }, "image/jpeg", 0.92);
};

const chosenMode = () => document.querySelector('input[name="mode"]:checked').value;
function showModeInfo() {
  const demo = chosenMode() === "simulation";
  byId("scenarioBlock").hidden = !demo;
  let description;
  if (demo) {
    description = "Simulasi menggunakan data contoh sesuai skenario. Rekomendasi mengikuti jawabanmu dan katalog asli.";
  } else if (!settings?.model_available) {
    description = "Model jerawat belum tersedia. Tambahkan acne.pt ke app/models/ atau gunakan Simulasi.";
  } else {
    const models = settings.optional_models ?? {};
    const available = ["deteksi jerawat"];
    if (models.skin_type) available.push("klasifikasi tipe kulit");
    if (models.pigmentation) available.push("segmentasi flek");
    description = "Model terpasang · " + available.join(", ") + ".";
  }
  byId("modeInfo").textContent = description;
}
byId("options").onchange = showModeInfo;
byId("settings").onclick = () => {
  document.querySelector('input[value="' + mode + '"]').checked = true;
  byId("scenario").value = scenario;
  showModeInfo();
  openDialog("options", "Pengaturan analisis");
};
byId("save").onclick = () => {
  byId("dialog").close();
  if (mode === chosenMode() && scenario === byId("scenario").value) return;
  mode = chosenMode();
  scenario = byId("scenario").value;
  updateSource();
  resetOutput();
  if (currentStep === "results") showStep("questions");
};

byId("questions").onsubmit = event => {
  event.preventDefault();
  if (pending || !photo) return;
  if (mode === "model" && !settings.model_available) {
    message("analysisError", "Model jerawat belum tersedia. Pilih Simulasi di pengaturan atau tambahkan acne.pt ke app/models/ lalu muat ulang.");
    return;
  }
  message("analysisError");
  const answers = {
    skin_type: byId("skin").value,
    age: byId("age").valueAsNumber,
    pregnant: byId("pregnant").checked,
    breastfeeding: byId("nursing").checked,
    sensitive: byId("sensitive").checked,
    allergies: byId("allergy").value.split(",").map(s => s.trim()).filter(Boolean)
  };
  pending = crypto.randomUUID();
  showStep("busy");
  analysisTimeout = setTimeout(() => {
    pending = null;
    showStep("questions");
    message("analysisError", "Server belum merespons. Periksa koneksi ke Streamlit lalu coba lagi.");
  }, 120000);
  send("setComponentValue", {
    value: {id: pending, photo: photo.split(",")[1], mode, scenario, answers}, dataType: "json"
  });
};

function append(parent, tag, text, className) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text) el.textContent = text;
  parent.append(el);
  return el;
}

function productLink(row, text, url) {
  const link = append(row, "a", text);
  link.href = url;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
}

function addIcon(parent, name, className = "icon") {
  const namespace = "http://www.w3.org/2000/svg";
  const icon = document.createElementNS(namespace, "svg");
  icon.setAttribute("class", className);
  icon.setAttribute("aria-hidden", "true");
  const use = document.createElementNS(namespace, "use");
  use.setAttribute("href", "#" + name);
  icon.append(use);
  parent.append(icon);
}

function renderProductSources(detail, product) {
  append(detail, "p", "BPOM " + product.bpom + " · " + product.bpom_registry_status +
    " saat diperiksa pada " + product.bpom_checked_at, "fine");
  const links = append(detail, "div", "", "product-links");
  productLink(links, "Sumber komposisi", product.inci_source_url);
  productLink(links, "Cek BPOM", product.bpom_source_url);
}

function showProductDetails(slot, product, reasons, alternatives) {
  const detail = byId("productDetails");
  detail.replaceChildren();
  append(detail, "p", slots[slot], "product-category");
  append(detail, "h3", "Alasan pemilihan");
  const list = append(detail, "ul", "", "product-reasons");
  reasons.forEach(reason => append(list, "li", reason.replaceAll("_", " ")));
  append(detail, "h3", "Sumber produk");
  renderProductSources(detail, product);
  if (alternatives.length) {
    const section = append(detail, "details");
    append(section, "summary", "Alternatif yang lolos filter (" + alternatives.length + ")");
    const choices = append(section, "ul", "", "product-alternatives");
    for (const alternative of alternatives) {
      const entry = append(choices, "li");
      append(entry, "h4", alternative.name);
      renderProductSources(entry, alternative);
    }
  }
  openDialog("productDetails", product.name);
}

function renderRoutine(root, result) {
  const section = append(root, "section", "", "routine");
  section.setAttribute("aria-labelledby", "routine-title");
  append(section, "h2", "Rutinitas perawatan").id = "routine-title";
  const grid = append(section, "ul", "", "routine-grid");
  Object.entries(result.routine).forEach(([slot, product]) => {
    const entry = append(grid, "li");
    const card = append(entry, product ? "button" : "div", "", "routine-card");
    card.dataset.slot = slot;
    const badge = append(card, "span", "", "routine-badge");
    addIcon(badge, "routine-" + slot);
    const copy = append(card, "span", "", "routine-copy");
    append(copy, "span", slots[slot], "routine-category");
    append(copy, "span", product?.name ?? "Belum ada produk yang lolos filter.", "routine-name");
    if (product) {
      card.type = "button";
      card.setAttribute("aria-haspopup", "dialog");
      addIcon(card, "arrow", "icon routine-arrow");
      card.onclick = () => showProductDetails(slot, product, result.reasons[slot], result.alternatives?.[slot] ?? []);
    }
  });
}

function renderOverview(root, cv, skinType) {
  const overview = append(root, "div", "", "result-overview");
  append(overview, "p", "", "notice modeNote");
  const area = cv.pigmentation.area_pct;
  const stats = append(overview, "dl", "", "stats");
  const values = [
    ["Tipe kulit · kuesioner", labels[skinType]],
    ["Jumlah lesi", cv.acne.count],
    ["Flek · seluruh foto", area == null ? null : (area > 0 && area < 0.05 ? "<0.1%" : area.toFixed(1) + "%")]
  ];
  for (const [label, value] of values) {
    const stat = append(stats, "div");
    append(stat, "dt", label);
    append(stat, "dd", String(value ?? "Belum tersedia"));
  }

  const missing = [];
  if (!cv.skin_type.label) missing.push("prediksi tipe kulit");
  if (area == null) missing.push("area flek");
  if (missing.length) append(overview, "p", "Hasil parsial · " + missing.join(" dan ") + " belum tersedia.", "fine");
}

function renderPhotoPreview(analysis, cv) {
  const {area_pct: area, confidence_cutoff: cutoff, preview: overlay} = cv.pigmentation;
  const figure = append(analysis, "figure", "", "analysis-preview");
  const imageLabel = cv.preview ? "Kotak prediksi jerawat" : "Foto yang diunggah untuk simulasi";
  const acneSource = cv.preview ? "data:image/jpeg;base64," + cv.preview : photo;
  const preview = document.createElement("img");
  const caption = document.createElement("figcaption");
  if (overlay) {
    const controls = append(figure, "div", "", "analysis-views");
    controls.setAttribute("role", "group");
    controls.setAttribute("aria-label", "Tampilan foto");
    const flek = append(controls, "button", "Segmentasi flek");
    const acne = append(controls, "button", "Kotak jerawat");
    flek.type = acne.type = "button";
    function showView(showFlek) {
      flek.setAttribute("aria-pressed", String(showFlek));
      acne.setAttribute("aria-pressed", String(!showFlek));
      preview.src = showFlek ? "data:image/jpeg;base64," + overlay : acneSource;
      preview.alt = showFlek ? "Foto dengan area prediksi flek berwarna merah muda" : imageLabel;
      caption.textContent = showFlek ? "Merah muda menandai area yang diprediksi sebagai flek." : "Kotak menandai area yang diprediksi sebagai jerawat.";
      caption.classList.toggle("flek-legend", showFlek);
    }
    flek.onclick = () => showView(true);
    acne.onclick = () => showView(false);
    showView(true);
  } else {
    preview.src = acneSource;
    preview.alt = imageLabel;
    if (cv.mode === "model") {
      caption.textContent = area === 0 && cutoff != null
        ? "Tidak ada area flek yang terdeteksi pada ambang " + Math.round(cutoff * 100) + "%."
        : "Pratinjau segmentasi flek belum tersedia.";
    }
  }
  figure.append(preview);
  if (caption.textContent) figure.append(caption);
}

function renderPhotoDetails(root, cv) {
  const analysis = append(root, "details", "", "result-disclosure");
  append(analysis, "summary", "Lihat foto dan detail analisis");
  renderPhotoPreview(analysis, cv);
  if (cv.acne.level != null) {
    append(analysis, "p", "Jerawat level " + cv.acne.level + "/3 berdasarkan jumlah lesi pada skala proyek.");
  }
  const {label: predicted, confidence} = cv.skin_type;
  if (predicted && confidence != null) {
    const origin = mode === "simulation" ? "Contoh prediksi" : "Prediksi dari foto";
    append(analysis, "p", origin + " · " + (labels[predicted] || predicted) + " (" +
      Math.round(confidence * 100) + "%). Rekomendasi mengikuti kuesioner.");
  }
  cv.notes.forEach(note => append(analysis, "p", note));
}

const exclusionLabels = new Map([
  ["BPOM/INCI belum memiliki bukti pemeriksaan yang lengkap", "Bukti belum lengkap"],
  ["Daftar INCI kosong", "Bukti belum lengkap"],
  ["Kategori tidak sesuai slot", "Kategori tidak sesuai"],
  ["Belum memenuhi batas usia pada metadata produk", "Batas usia"],
  ["Tidak ditag untuk tipe kulit ini", "Tipe kulit tidak cocok"],
  ["Lebih dari satu kelompok aktif iritatif; dibatasi oleh kebijakan MVP", "Batas bahan aktif"],
  ["Aktif iritatif dibatasi ke slot treatment pada MVP", "Batas bahan aktif"],
  ["Mengandung retinoid/hydroquinone", "Hamil atau menyusui"],
  ["Treatment ditunda selama hamil/menyusui pada MVP", "Hamil atau menyusui"],
  ["Mengandung pewangi/alcohol denat", "Kulit sensitif"],
  ["Treatment iritatif ditunda untuk kulit sensitif pada MVP", "Kulit sensitif"],
  ["Tidak cocok dengan kandidat kebutuhan bahan aktif", "Bahan aktif tidak cocok"]
]);

function renderExclusions(root, exclusionsBySlot, names) {
  const details = append(root, "details", "", "result-disclosure");
  append(details, "summary", "Produk yang disisihkan");

  const groups = new Map();
  for (const exclusions of Object.values(exclusionsBySlot)) {
    for (const [id, reasons] of Object.entries(exclusions)) {
      for (const reason of reasons) {
        const label = reason.startsWith("Cocok dengan alergi yang diisi: ")
          ? "Alergi bahan" : exclusionLabels.get(reason) ?? "Alasan lainnya";
        if (!groups.has(label)) groups.set(label, {products: new Set(), rules: new Map()});
        const {products, rules} = groups.get(label);
        products.add(id);
        if (!rules.has(reason)) rules.set(reason, new Set());
        rules.get(reason).add(id);
      }
    }
  }

  if (!groups.size) {
    append(details, "p", "Tidak ada produk yang disisihkan.");
    return;
  }

  append(details, "p", "Satu produk bisa masuk beberapa kelompok.", "exclusion-note");
  const groupList = append(details, "div", "", "exclusion-groups");
  for (const [label, {products, rules}] of groups) {
    const group = append(groupList, "details", "", "exclusion-group");
    const summary = append(group, "summary", label + " ");
    append(summary, "span", products.size + " produk", "exclusion-count");
    const content = append(group, "div", "", "exclusion-rules");
    for (const [reason, ids] of rules) {
      const rule = append(content, "div", "", "exclusion-rule");
      append(rule, "p", reason);
      const list = append(rule, "ul", "", "exclusion-products");
      for (const id of ids) append(list, "li", names[id] ?? id);
    }
  }
}

function renderResultNotes(root, result, names, cv) {
  const extra = append(root, "div", "", "result-notes");
  const warnings = append(extra, "div", "", "result-warnings");
  renderPhotoDetails(extra, cv);
  const notes = append(extra, "details", "", "result-disclosure");
  append(notes, "summary", "Bahan aktif dan catatan perawatan");
  const needs = append(notes, "ul", "", "ingredient-list");
  for (const item of result.needs) append(needs, "li", item.replaceAll("_", " "));
  if (result.needs.length) {
    append(notes, "p", "Konsentrasi produk belum dinilai. Bahan ini tidak perlu digunakan sekaligus.");
  } else {
    append(notes, "p", "Belum ada bahan khusus yang lolos filter.");
  }
  for (const note of result.messages) {
    if (note.startsWith("MODE SIMULASI")) continue;
    const important = /^(Bukan diagnosis medis|Jerawat level tinggi|Hamil\/menyusui:)/.test(note);
    append(important ? warnings : notes, "p", note, "fine");
  }

  renderExclusions(extra, result.exclusions, names);
}

function showResults({cv, result, names}) {
  const root = byId("summary");
  root.replaceChildren();
  renderOverview(root, cv, result.skin_type);
  renderRoutine(root, result);
  renderResultNotes(root, result, names, cv);
  updateSource();
  showStep("results");
}

window.addEventListener("message", event => {
  if (event.source !== window.parent || event.origin !== location.origin || event.data?.type !== "streamlit:render") return;
  settings = event.data.args;
  if (!scenario) {
    settings.scenarios.forEach(name => byId("scenario").add(new Option(name, name)));
    scenario = settings.scenarios[1] ?? settings.scenarios[0];
    byId("catalog").textContent = settings.catalog;
    updateSource();
  }
  const reply = settings.reply;
  if (!pending || reply?.id !== pending) return;
  clearTimeout(analysisTimeout);
  pending = null;
  if (reply.error) {
    showStep("questions");
    message("analysisError", reply.error + " Periksa pengaturan atau kembali untuk mengganti foto.");
  } else {
    showResults(reply);
  }
});
send("componentReady", {apiVersion: 1});
send("setFrameHeight", {height: innerHeight});
