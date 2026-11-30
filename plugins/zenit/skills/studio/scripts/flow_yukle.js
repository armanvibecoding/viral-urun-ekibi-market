// Uploading a start frame to Google Flow (Claude in Chrome). Flow's "Upload" button creates the file input at click time
// and removes it; setFiles is wasted. Working method (measured): add a hidden persistent <input type=file>
// -> give the file to it with the file_upload tool -> remove the open menu/backdrop (.cdk-overlay-backdrop) elements ->
// send dragenter/dragover/drop to the media area with a DataTransfer. The UI may change: if the frame does not
// APPEAR in the media area, ask the user for a single drag-and-drop. On first upload Flow asks for a "usage rights" confirmation:
// the user accepts once.

// STEP 1 (javascript_tool): add the hidden input.
(() => {
  let i = document.getElementById('ek-dosya');
  if (!i) { i = document.createElement('input'); i.type = 'file'; i.id = 'ek-dosya';
    i.accept = 'image/*'; i.style.display = 'none'; document.body.appendChild(i); }
  return 'hazır: #ek-dosya';
})();

// STEP 2: give the file to the attachment input element ('#ek-dosya') with the file_upload tool (get its ref via find/read_page).

// STEP 3 (javascript_tool): remove the backdrop and drop onto the media area. Verify the TARGET selector with read_page;
// if not found, the drop goes to the element in the middle of the page.
(() => {
  const i = document.getElementById('ek-dosya');
  if (!i || !i.files.length) return 'dosya yok: önce ADIM 2';
  document.querySelectorAll('.cdk-overlay-backdrop').forEach(e => e.remove());
  const HEDEF = document.querySelector('[aria-label*="medya" i], [aria-label*="media" i], main')
    || document.elementFromPoint(innerWidth / 2, innerHeight / 2);
  const dt = new DataTransfer(); dt.items.add(i.files[0]);
  for (const t of ['dragenter', 'dragover', 'drop'])
    HEDEF.dispatchEvent(new DragEvent(t, { bubbles: true, cancelable: true, dataTransfer: dt }));
  return 'bırakıldı: ' + i.files[0].name + ' -> ' + (HEDEF.getAttribute('aria-label') || HEDEF.tagName);
})();
// Then SEE the frame in the media area with a screenshot (upload 100%). Do not move to production without seeing it.
