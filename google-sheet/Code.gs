/**
 * Lưu lời chúc / xác nhận tham dự từ thiệp cưới vào Google Sheet.
 * Cách cài: xem google-sheet/HUONG-DAN.md
 *
 *  - doPost: thiệp gửi 1 lời chúc  -> thêm 1 dòng vào sheet "LoiChuc"
 *  - doGet : thiệp đọc danh sách lời chúc để hiện cho mọi khách cùng xem
 */
// ID của Google Sheet (đoạn giữa /d/ và /edit trong link sheet).
// Để trống '' nếu dán script trực tiếp vào sheet (Tiện ích → Apps Script).
const SHEET_ID = '1feprJhe68w2FPzZe7C9VB4rtw8OKsbn5ZlFkobL97_w';
const SHEET_NAME = 'LoiChuc';
const HEADERS = ['Thời gian', 'Tên', 'Quan hệ', 'Lời chúc', 'Tham dự'];
const MAX_SHOW = 200;            // số lời chúc tối đa trả về cho thiệp

function getSheet_() {
  const ss = SHEET_ID ? SpreadsheetApp.openById(SHEET_ID) : SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) sh = ss.insertSheet(SHEET_NAME);
  if (sh.getLastRow() === 0) {
    sh.appendRow(HEADERS);
    sh.getRange(1, 1, 1, HEADERS.length).setFontWeight('bold').setBackground('#f5edf1');
    sh.setFrozenRows(1);
  }
  return sh;
}

// chặn công thức (=, +, -, @) để không ai chèn công thức vào sheet
function clean_(v, max) {
  let s = String(v == null ? '' : v).trim().slice(0, max);
  if (/^[=+\-@]/.test(s)) s = "'" + s;
  return s;
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    let d = {};
    try { d = JSON.parse(e.postData.contents); } catch (_) { d = e.parameter || {}; }
    const name = clean_(d.name, 60);
    if (!name) return json_({ ok: false, error: 'missing name' });
    getSheet_().appendRow([
      new Date(),
      name,
      clean_(d.relation, 60),
      clean_(d.wish, 300),
      clean_(d.attend, 60),
    ]);
    return json_({ ok: true });
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  const sh = getSheet_();
  const n = sh.getLastRow() - 1;
  if (n <= 0) return json_({ ok: true, wishes: [] });
  const start = Math.max(2, sh.getLastRow() - MAX_SHOW + 1);
  const rows = sh.getRange(start, 1, sh.getLastRow() - start + 1, 4).getValues();
  const wishes = rows
    .filter(r => r[3])                                     // chỉ trả về dòng có lời chúc
    .map(r => ({ name: String(r[1]).replace(/^'/, ''), relation: String(r[2]).replace(/^'/, ''), wish: String(r[3]).replace(/^'/, '') }));
  return json_({ ok: true, wishes });                      // không trả về cột "Tham dự"
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
