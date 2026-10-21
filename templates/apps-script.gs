/**
 * Content Agent — cầu nối giữa Google Sheets và Claude (plugin content-agent).
 *
 * Mã này nằm sẵn trong file Sheets mẫu. Khi học viên "Tạo bản sao", mã được copy theo.
 * Học viên chỉ cần: menu Content Agent → Kết nối Claude → làm theo 4 bước trong hộp thoại.
 *
 * Mã KHÔNG chứa quy tắc nghiệp vụ (trạng thái, điểm duyệt) — các quy tắc đó nằm ở lệnh `sheet`
 * trong plugin. Ở đây chỉ: kiểm tra mã bí mật, tạo tab/cột, đọc, thêm, sửa dòng (có khoá chống ghi đè).
 */

var TOKEN_KEY = 'CONTENT_AGENT_TOKEN';

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Content Agent')
    .addItem('Kết nối Claude', 'connectClaude')
    .addItem('Tạo thư mục Google Drive cho brand', 'createDriveFolder')
    .addSeparator()
    .addItem('Đổi mã kết nối (vô hiệu mã cũ)', 'rotateToken')
    .addToUi();
}

function getToken_() {
  var props = PropertiesService.getScriptProperties();
  var t = props.getProperty(TOKEN_KEY);
  if (!t) {
    t = Utilities.getUuid().replace(/-/g, '');
    props.setProperty(TOKEN_KEY, t);
  }
  return t;
}

function rotateToken() {
  PropertiesService.getScriptProperties().deleteProperty(TOKEN_KEY);
  getToken_();
  SpreadsheetApp.getUi().alert('Đã tạo mã kết nối mới. Mã cũ không dùng được nữa. Mở lại "Kết nối Claude" để lấy mã mới.');
}

function connectClaude() {
  var token = getToken_();
  var url = '';
  try { url = ScriptApp.getService().getUrl() || ''; } catch (e) {}
  var deployed = url && url.indexOf('/exec') > -1;
  var html =
    '<div style="font-family:Arial;font-size:13px;line-height:1.6">' +
    '<b>Bước 1.</b> Trong cửa sổ Apps Script (Tiện ích mở rộng → Apps Script): bấm <b>Triển khai → Tùy chọn triển khai mới</b>.<br>' +
    '<b>Bước 2.</b> Chọn loại <b>Ứng dụng web</b>. Thực thi với tư cách: <b>Tôi</b>. Người có quyền truy cập: <b>Bất kỳ ai</b>. Bấm Triển khai, cấp quyền.<br>' +
    '<b>Bước 3.</b> Copy <b>URL ứng dụng web</b> (kết thúc bằng /exec).<br>' +
    '<b>Bước 4.</b> Trong Claude, chạy <code>/content-agent:setup</code> và dán URL cùng mã kết nối dưới đây.<br><br>' +
    (deployed ? 'URL đang triển khai: <input style="width:100%" readonly value="' + url + '"><br>' : '') +
    'Mã kết nối (giữ kín, như mật khẩu):<br><input style="width:100%" readonly value="' + token + '">' +
    '<p style="color:#666">Ai có cả URL và mã này đều ghi được vào file Sheets. Nếu lộ, dùng menu "Đổi mã kết nối".</p>' +
    '</div>';
  SpreadsheetApp.getUi().showModalDialog(HtmlService.createHtmlOutput(html).setWidth(560).setHeight(380), 'Kết nối Claude');
}

function createDriveFolder() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var brand = configGet_('brand') || ss.getName();
  var root = DriveApp.createFolder('Content System – ' + brand);
  ['01 Brand Kit', '02 Tư liệu (ảnh, footage)', '03 Sản phẩm ảnh', '04 Sản phẩm video', '05 Nội dung dài'].forEach(function (n) {
    root.createFolder(n);
  });
  configSet_('drive_url', root.getUrl());
  SpreadsheetApp.getUi().alert('Đã tạo thư mục: ' + root.getUrl() + '\nĐã ghi vào tab Config (drive_url).');
}

function configGet_(key) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Config');
  if (!sh) return '';
  var v = sh.getDataRange().getValues();
  for (var i = 1; i < v.length; i++) if (v[i][0] === key) return String(v[i][1]);
  return '';
}

function configSet_(key, value) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName('Config') || ss.insertSheet('Config');
  if (sh.getLastRow() === 0) sh.appendRow(['ID', 'Giá trị', 'Ghi chú']);
  var v = sh.getDataRange().getValues();
  for (var i = 1; i < v.length; i++) {
    if (v[i][0] === key) { sh.getRange(i + 1, 2).setValue(value); return; }
  }
  sh.appendRow([key, value, '']);
}

// ------------------------------------------------------------------ web app

function doGet() {
  return ContentService.createTextOutput('Content Agent đang chạy. Dùng lệnh `sheet` trong Claude để kết nối.');
}

function doPost(e) {
  var out;
  try {
    var req = JSON.parse(e.postData.contents);
    if (!req.token || req.token !== getToken_()) throw new Error('Sai mã kết nối');
    switch (req.action) {
      case 'ping': out = { sheetName: SpreadsheetApp.getActiveSpreadsheet().getName() }; break;
      case 'ensureSchema': out = withLock_(function () { return ensureSchema_(req.schema); }); break;
      case 'getRows': out = { rows: getRows_(req.tab) }; break;
      case 'appendRows': out = withLock_(function () { return { ids: appendRows_(req.tab, req.rows, req.idPrefix, req.idWidth) }; }); break;
      case 'updateRow': out = withLock_(function () { updateRow_(req.tab, req.id, req.set); return {}; }); break;
      default: throw new Error('Hành động không hỗ trợ: ' + req.action);
    }
    out.ok = true;
  } catch (err) {
    out = { ok: false, error: String(err && err.message ? err.message : err) };
  }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}

function withLock_(fn) {
  var lock = LockService.getDocumentLock();
  if (!lock.tryLock(20000)) throw new Error('File đang bận, thử lại sau ít giây');
  try { return fn(); } finally { lock.releaseLock(); }
}

function sheet_(tab) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(tab);
  if (!sh) throw new Error('Chưa có tab ' + tab + ' — chạy `sheet init`');
  return sh;
}

function headers_(sh) {
  var lc = sh.getLastColumn();
  return lc ? sh.getRange(1, 1, 1, lc).getValues()[0].map(String) : [];
}

function ensureSchema_(schema) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var created = [];
  Object.keys(schema.tabs).forEach(function (tab) {
    var spec = schema.tabs[tab];
    var sh = ss.getSheetByName(tab);
    if (!sh) { sh = ss.insertSheet(tab); created.push(tab); }
    var head = headers_(sh);
    spec.columns.forEach(function (c) {
      if (head.indexOf(c) === -1) { head.push(c); sh.getRange(1, head.length).setValue(c); }
    });
    var maxRows = Math.max(sh.getMaxRows(), 1000);
    if (sh.getMaxRows() < maxRows) sh.insertRowsAfter(sh.getMaxRows(), maxRows - sh.getMaxRows());
    sh.getRange(1, 1, 1, head.length).setFontWeight('bold').setBackground('#EEEDFE');
    sh.setFrozenRows(1);
    sh.setFrozenColumns(1);
    sh.getRange(2, 1, maxRows - 1, head.length).setNumberFormat('@').setWrap(false);
    var enums = spec.enums || {};
    Object.keys(enums).forEach(function (col) {
      var idx = head.indexOf(col);
      if (idx === -1) return;
      var rule = SpreadsheetApp.newDataValidation().requireValueInList(enums[col], true).setAllowInvalid(false).build();
      sh.getRange(2, idx + 1, maxRows - 1, 1).setDataValidation(rule);
    });
  });
  var def = ss.getSheetByName('Sheet1') || ss.getSheetByName('Trang tính1');
  if (def && def.getLastRow() === 0 && ss.getSheets().length > 1) ss.deleteSheet(def);
  return { created: created };
}

function getRows_(tab) {
  var sh = sheet_(tab);
  var lr = sh.getLastRow(), lc = sh.getLastColumn();
  if (lr < 2) return [];
  var vals = sh.getRange(1, 1, lr, lc).getDisplayValues();
  var head = vals[0];
  var rows = [];
  for (var i = 1; i < vals.length; i++) {
    if (!vals[i][0]) continue;
    var r = {};
    for (var j = 0; j < head.length; j++) r[head[j]] = vals[i][j];
    rows.push(r);
  }
  return rows;
}

function nextId_(existing, prefix, width) {
  var n = 0;
  existing.forEach(function (id) {
    if (id.indexOf(prefix) === 0) {
      var m = id.substring(prefix.length).match(/^(\d+)/);
      if (m) n = Math.max(n, parseInt(m[1], 10));
    }
  });
  var s = String(n + 1);
  while (width && s.length < width) s = '0' + s;
  return prefix + s;
}

function appendRows_(tab, rows, prefix, width) {
  var sh = sheet_(tab);
  var head = headers_(sh);
  var lr = sh.getLastRow();
  var existing = lr > 1 ? sh.getRange(2, 1, lr - 1, 1).getDisplayValues().map(function (x) { return x[0]; }) : [];
  var ids = [], matrix = [];
  rows.forEach(function (r) {
    if (!r.ID) {
      if (!prefix) throw new Error('Thiếu ID cho tab ' + tab);
      r.ID = nextId_(existing, prefix, width);
    }
    if (existing.indexOf(r.ID) > -1) throw new Error('ID ' + r.ID + ' đã tồn tại trong ' + tab);
    existing.push(r.ID);
    ids.push(r.ID);
    matrix.push(head.map(function (c) { return r[c] === undefined || r[c] === null ? '' : String(r[c]); }));
  });
  if (matrix.length) sh.getRange(lr + 1, 1, matrix.length, head.length).setValues(matrix);
  return ids;
}

function updateRow_(tab, id, set) {
  var sh = sheet_(tab);
  var head = headers_(sh);
  var lr = sh.getLastRow();
  var ids = lr > 1 ? sh.getRange(2, 1, lr - 1, 1).getDisplayValues().map(function (x) { return x[0]; }) : [];
  var idx = ids.indexOf(id);
  if (idx === -1) throw new Error('Không thấy ' + id + ' trong ' + tab);
  Object.keys(set).forEach(function (col) {
    var c = head.indexOf(col);
    if (c === -1) throw new Error('Không có cột ' + col + ' trong ' + tab);
    sh.getRange(idx + 2, c + 1).setValue(String(set[col]));
  });
}
