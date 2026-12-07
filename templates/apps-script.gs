/**
 * Content Agent — cầu nối giữa Google Sheets và Claude (plugin content-agent, v4).
 *
 * Mã nằm sẵn trong file Sheets mẫu. Học viên chỉ cần: menu Content Agent → Kết nối Claude → làm theo hướng dẫn.
 * Triển khai MỘT lần ở file đầu tiên; các tháng sau tạo bản sao file mẫu rồi dùng menu
 * "Cho phép Claude dùng file kỳ mới" — không phải triển khai lại.
 *
 * Mã này:
 *  - tìm tab theo tên, tìm dòng tiêu đề và cột theo TÊN (không phụ thuộc vị trí cột)
 *  - chỉ ghi đúng các ô được yêu cầu: không ghi đè công thức, không đổi định dạng, kiểm tra dropdown
 *  - chặn ghi cột/giá trị duyệt (Đã duyệt, Người duyệt…) nếu không đi qua lệnh duyệt có lời xác nhận,
 *    và mọi lệnh duyệt đều ghi vào tab ẩn "_Log duyệt"
 *  - không tự tạo tab, trừ 2 tab ẩn _Config và _Log duyệt khi Claude được bạn đồng ý (`sheet init --dong-y`)
 * Quy tắc quy trình đầy đủ nằm ở lệnh `sheet` trong plugin.
 */

var VERSION = 'v5';
var TOKEN_KEY = 'CONTENT_AGENT_TOKEN';
var ALLOWED_KEY = 'CONTENT_AGENT_FILES';
var CONFIG_TAB = '_Config';
var LOG_TAB = '_Log duyệt';

var GUARD_COLS = ['Người chốt', 'Ngày chốt', 'Người kiểm tra', 'Ngày xác nhận', 'Người duyệt', 'Ngày duyệt',
  'Người duyệt Calendar', 'Ngày duyệt Calendar', 'Người duyệt chữ', 'Ngày duyệt chữ', 'Người duyệt cuối', 'Ngày duyệt cuối'];
var GUARD_VALUES = {
  'Trạng thái brief': ['Đã chốt'],
  'Trạng thái Research': ['Idea ưu tiên', 'Chưa chọn'],
  'Trạng thái duyệt Strategy': ['Đã duyệt'],
  'Trạng thái duyệt Calendar': ['Đã duyệt'],
  'Trạng thái Content': ['Đã duyệt chữ', 'Chờ đăng'],
  'Trạng thái duyệt chữ': ['Đã duyệt'],
  'Trạng thái duyệt cuối': ['Đã duyệt']
};

// ------------------------------------------------------------------ menu

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Content Agent')
    .addItem('Kết nối Claude', 'connectClaude')
    .addItem('Cho phép Claude dùng file kỳ mới', 'allowFile')
    .addItem('Tạo thư mục Google Drive cho brand', 'createDriveFolder')
    .addSeparator()
    .addItem('Đổi mã kết nối (vô hiệu mã cũ)', 'rotateToken')
    .addToUi();
}

function getToken_() {
  var props = PropertiesService.getScriptProperties();
  var t = props.getProperty(TOKEN_KEY);
  if (!t) {
    t = Utilities.getUuid().replace(/-/g, '') + Utilities.getUuid().replace(/-/g, '').substring(0, 8);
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
    '<b>Bước 1.</b> Tiện ích mở rộng → Apps Script → <b>Triển khai → Tùy chọn triển khai mới</b>.<br>' +
    '<b>Bước 2.</b> Loại <b>Ứng dụng web</b>. Thực thi với tư cách: <b>Tôi</b>. Người có quyền truy cập: <b>Bất kỳ ai</b>. Triển khai, cấp quyền.<br>' +
    '<b>Bước 3.</b> Copy <b>URL ứng dụng web</b> (kết thúc bằng /exec).<br>' +
    '<b>Bước 4.</b> Trong Claude, chạy <code>/content-agent:setup</code>, dán URL, mã kết nối dưới đây và link file Sheets này.<br><br>' +
    (deployed ? 'URL đang triển khai: <input style="width:100%" readonly value="' + url + '"><br>' : '') +
    'Mã kết nối (giữ kín như mật khẩu):<br><input style="width:100%" readonly value="' + token + '">' +
    '<p style="color:#666">"Bất kỳ ai" nghĩa là ai có link + mã mới gọi được; không có mã thì bị từ chối. ' +
    'Nếu lộ mã, dùng menu "Đổi mã kết nối".</p></div>';
  SpreadsheetApp.getUi().showModalDialog(HtmlService.createHtmlOutput(html).setWidth(580).setHeight(400), 'Kết nối Claude');
}

function allowFile() {
  var ui = SpreadsheetApp.getUi();
  var r = ui.prompt('Cho phép Claude dùng file kỳ mới', 'Dán link file Google Sheets của kỳ mới (bản sao từ file mẫu):', ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK) return;
  var m = r.getResponseText().match(/\/d\/([A-Za-z0-9_-]{20,})/);
  if (!m) { ui.alert('Link không đúng dạng Google Sheets.'); return; }
  var ss = SpreadsheetApp.openById(m[1]);
  var props = PropertiesService.getScriptProperties();
  var list = JSON.parse(props.getProperty(ALLOWED_KEY) || '[]');
  if (list.indexOf(m[1]) === -1) list.push(m[1]);
  props.setProperty(ALLOWED_KEY, JSON.stringify(list));
  ui.alert('Đã cho phép: ' + ss.getName() + '\nTrong Claude: sheet ky add <mã kỳ> --sheet-url <link>');
}

function createDriveFolder() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var brand = configGet_(ss, 'brand') || ss.getName();
  var root = DriveApp.createFolder('Content System – ' + brand);
  ['01 Brand Kit', '02 Tư liệu (ảnh, footage)', '03 Sản phẩm ảnh', '04 Sản phẩm video', '05 Nội dung dài', '06 Content tham khảo'].forEach(function (n) {
    root.createFolder(n);
  });
  configSet_(ss, 'drive_url', root.getUrl());
  SpreadsheetApp.getUi().alert('Đã tạo thư mục: ' + root.getUrl());
}

// ------------------------------------------------------------------ web app

function doGet() {
  return ContentService.createTextOutput('Content Agent ' + VERSION + ' đang chạy. Dùng lệnh `sheet` trong Claude.');
}

function doPost(e) {
  var out;
  try {
    var req = JSON.parse(e.postData.contents);
    if (!req.token || req.token !== getToken_()) throw new Error('Sai mã kết nối');
    var ss = openFile_(req.spreadsheetId);
    var n = req.searchRows || 10;
    switch (req.action) {
      case 'ping': out = { sheetName: ss.getName(), version: VERSION }; break;
      case 'listSheets': out = { sheets: ss.getSheets().map(function (s) { return { title: s.getName(), hidden: s.isSheetHidden() }; }) }; break;
      case 'inspect': out = { values: inspect_(ss, req.tab, req.rows || 10) }; break;
      case 'getRows': out = getRows_(ss, req.tab, req.idCol, n); break;
      case 'appendRows': out = withLock_(function () { return { ids: appendRows_(ss, req.tab, req.idCol, req.rows, req.idPrefix, req.idWidth, n, true) }; }); break;
      case 'updateRow': out = withLock_(function () { updateRow_(ss, req.tab, req.idCol, req.id, req.set, n, true); return {}; }); break;
      case 'formRead': out = formRead_(ss, req.tab, req.labelCol, req.valueCol, req.marker, req.tableRows || 50); break;
      case 'formWrite': out = withLock_(function () { formWrite_(ss, req.tab, req.labelCol, req.valueCol, req.marker, req.set, req.table, req.tableRows || 50, true); return {}; }); break;
      case 'approve': out = withLock_(function () { return { logId: approve_(ss, req, n) }; }); break;
      case 'ensureHidden': out = withLock_(function () { return { created: ensureHidden_(ss, req.specs) }; }); break;
      case 'configSet': out = withLock_(function () { configSet_(ss, req.key, req.value); return {}; }); break;
      case 'createDoc': out = { url: createDoc_(ss, req.name, req.text) }; break;
      case 'uploadFile': out = { url: uploadFile_(ss, req.name, req.mime, req.data, req.folder) }; break;
      default: throw new Error('Hành động không hỗ trợ: ' + req.action);
    }
    out.ok = true;
  } catch (err) {
    out = { ok: false, error: String(err && err.message ? err.message : err) };
  }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}

function openFile_(id) {
  var active = SpreadsheetApp.getActiveSpreadsheet();
  if (!id || (active && active.getId() === id)) return active;
  var list = JSON.parse(PropertiesService.getScriptProperties().getProperty(ALLOWED_KEY) || '[]');
  if (list.indexOf(id) === -1) {
    throw new Error('File này chưa được cho phép. Trong file Sheets đã kết nối: menu Content Agent → "Cho phép Claude dùng file kỳ mới".');
  }
  return SpreadsheetApp.openById(id);
}

function withLock_(fn) {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(25000)) throw new Error('File đang bận, thử lại sau ít giây');
  try { return fn(); } finally { lock.releaseLock(); }
}

function sheet_(ss, tab) {
  var sh = ss.getSheetByName(tab);
  if (!sh) throw new Error('Không có tab "' + tab + '" — chạy `sheet check` để xem gợi ý ánh xạ');
  return sh;
}

function inspect_(ss, tab, n) {
  var sh = sheet_(ss, tab);
  var lr = Math.min(sh.getLastRow(), n), lc = sh.getLastColumn();
  if (!lr || !lc) return [];
  return sh.getRange(1, 1, lr, lc).getDisplayValues();
}

// ------------------------------------------------------------------ bảng (tiêu đề ở dòng bất kỳ)

function locate_(sh, idCol, n) {
  var lc = sh.getLastColumn();
  var lr = Math.min(Math.max(sh.getLastRow(), 1), n);
  if (!lc) throw new Error('Tab "' + sh.getName() + '" trống');
  var top = sh.getRange(1, 1, lr, lc).getDisplayValues();
  for (var i = 0; i < top.length; i++) {
    var row = top[i].map(function (x) { return String(x).trim(); });
    var idx = row.indexOf(idCol);
    if (idx > -1) return { headerRow: i + 1, headers: row, idIdx: idx };
  }
  throw new Error('Tab "' + sh.getName() + '": không thấy cột "' + idCol + '" trong ' + n + ' dòng đầu');
}

function listOf_(dv) {
  if (!dv) return null;
  if (dv.getCriteriaType() !== SpreadsheetApp.DataValidationCriteria.VALUE_IN_LIST) return null;
  return dv.getCriteriaValues()[0].map(String);
}

function getRows_(ss, tab, idCol, n) {
  var sh = sheet_(ss, tab);
  var loc = locate_(sh, idCol, n);
  var lr = sh.getLastRow(), lc = loc.headers.length;
  var dropdowns = {};
  if (sh.getMaxRows() > loc.headerRow) {
    var dvs = sh.getRange(loc.headerRow + 1, 1, 1, lc).getDataValidations()[0];
    for (var j = 0; j < lc; j++) { var l = listOf_(dvs[j]); if (l && loc.headers[j]) dropdowns[loc.headers[j]] = l; }
  }
  var rows = [];
  if (lr > loc.headerRow) {
    var vals = sh.getRange(loc.headerRow + 1, 1, lr - loc.headerRow, lc).getDisplayValues();
    for (var i = 0; i < vals.length; i++) {
      if (!String(vals[i][loc.idIdx]).trim()) continue;
      var r = { _row: loc.headerRow + 1 + i };
      for (var k = 0; k < lc; k++) if (loc.headers[k]) r[loc.headers[k]] = vals[i][k];
      rows.push(r);
    }
  }
  return { header_row: loc.headerRow, headers: loc.headers, dropdowns: dropdowns, rows: rows };
}

// --- kiểm tra trước khi ghi một ô
function mapping_(ss) {
  try {
    return { cols: JSON.parse(configGet_(ss, 'anh_xa_cot') || '{}'), vals: JSON.parse(configGet_(ss, 'anh_xa_gia_tri') || '{}') };
  } catch (e) { return { cols: {}, vals: {} }; }
}

function guardCheck_(map, header, value) {
  var canon = map.cols[header] || header;
  var v = (map.vals[canon] && map.vals[canon][value]) || value;
  if (GUARD_COLS.indexOf(canon) > -1) throw new Error('CHẶN: cột "' + header + '" chỉ ghi qua lệnh duyệt (sheet approve).');
  if (GUARD_VALUES[canon] && GUARD_VALUES[canon].indexOf(v) > -1) throw new Error('CHẶN: "' + header + ' = ' + value + '" chỉ đạt được qua lệnh duyệt.');
}

function cellValue_(v) {
  if (v === null || v === undefined) return '';
  var s = String(v);
  if (/^-?\d+(\.\d+)?$/.test(s) && s.length < 15 && !/^0\d/.test(s)) return Number(s);
  if (s.charAt(0) === '=') return "'" + s;
  return s;
}

function checkCell_(header, value, formula, dv, tab) {
  if (formula) throw new Error('CHẶN: "' + header + '" ở tab "' + tab + '" là ô công thức — không ghi đè.');
  var list = listOf_(dv);
  if (list && value !== '' && list.indexOf(String(value)) === -1) {
    throw new Error('"' + value + '" không có trong dropdown cột "' + header + '" (' + tab + '). Chỉ nhận: ' + list.join(' | '));
  }
}

function protectedTab_(tab) {
  if (tab === LOG_TAB) throw new Error('CHẶN: nhật ký duyệt chỉ ghi qua lệnh duyệt.');
  if (tab === CONFIG_TAB) throw new Error('CHẶN: _Config ghi qua configSet.');
}

function nextId_(existing, prefix, width) {
  var n = 0;
  existing.forEach(function (id) {
    if (id.indexOf(prefix) === 0) {
      var m = id.substring(prefix.length).match(/^(\d+)$/);
      if (m) n = Math.max(n, parseInt(m[1], 10));
    }
  });
  var s = String(n + 1);
  while (width && s.length < width) s = '0' + s;
  return prefix + s;
}

function appendRows_(ss, tab, idCol, rows, prefix, width, n, guarded) {
  if (guarded) protectedTab_(tab);
  var sh = sheet_(ss, tab);
  var loc = locate_(sh, idCol, n);
  var lc = loc.headers.length;
  var first = loc.headerRow + 1;
  var lr = Math.max(sh.getLastRow(), loc.headerRow);
  var idVals = lr >= first ? sh.getRange(first, loc.idIdx + 1, lr - loc.headerRow, 1).getDisplayValues().map(function (x) { return String(x[0]).trim(); }) : [];
  var existing = idVals.filter(function (x) { return x; });
  var map = guarded ? mapping_(ss) : null;
  var ids = [], cursor = 0;
  rows.forEach(function (r) {
    Object.keys(r).forEach(function (k) { if (loc.headers.indexOf(k) === -1) throw new Error('Tab "' + tab + '" không có cột "' + k + '"'); });
    if (!r[idCol]) {
      if (!prefix) throw new Error('Thiếu ' + idCol);
      r[idCol] = nextId_(existing, prefix, width);
    }
    if (existing.indexOf(r[idCol]) > -1) throw new Error(r[idCol] + ' đã tồn tại trong ' + tab);
    while (cursor < idVals.length && idVals[cursor]) cursor++;
    var rowNum = first + cursor;
    if (rowNum > sh.getMaxRows()) sh.insertRowsAfter(sh.getMaxRows(), 50);
    var rng = sh.getRange(rowNum, 1, 1, lc);
    var vals = rng.getValues()[0], fs = rng.getFormulas()[0], dvs = rng.getDataValidations()[0];
    var out = [];
    for (var j = 0; j < lc; j++) {
      var h = loc.headers[j];
      if (h && Object.prototype.hasOwnProperty.call(r, h)) {
        var v = cellValue_(r[h]);
        checkCell_(h, String(r[h] === null ? '' : r[h]), fs[j], dvs[j], tab);
        if (guarded && String(r[h]) !== '') guardCheck_(map, h, String(r[h]));
        out.push(v);
      } else {
        out.push(fs[j] ? fs[j] : vals[j]);
      }
    }
    rng.setValues([out]);
    idVals[cursor] = r[idCol];
    existing.push(r[idCol]);
    ids.push(r[idCol]);
  });
  return ids;
}

function updateRow_(ss, tab, idCol, id, set, n, guarded) {
  if (guarded) protectedTab_(tab);
  var sh = sheet_(ss, tab);
  var loc = locate_(sh, idCol, n);
  var lr = sh.getLastRow();
  if (lr <= loc.headerRow) throw new Error('Không thấy ' + id + ' trong ' + tab);
  var ids = sh.getRange(loc.headerRow + 1, loc.idIdx + 1, lr - loc.headerRow, 1).getDisplayValues().map(function (x) { return String(x[0]).trim(); });
  var i = ids.indexOf(id);
  if (i === -1) throw new Error('Không thấy ' + id + ' trong ' + tab);
  var rowNum = loc.headerRow + 1 + i;
  var map = guarded ? mapping_(ss) : null;
  var plan = [];
  Object.keys(set).forEach(function (col) {
    var c = loc.headers.indexOf(col);
    if (c === -1) throw new Error('Tab "' + tab + '" không có cột "' + col + '"');
    var cell = sh.getRange(rowNum, c + 1);
    checkCell_(col, String(set[col]), cell.getFormula(), cell.getDataValidation(), tab);
    if (guarded) guardCheck_(map, col, String(set[col]));
    plan.push([cell, cellValue_(set[col])]);
  });
  plan.forEach(function (p) { p[0].setValue(p[1]); });
}

// ------------------------------------------------------------------ biểu mẫu Strategy

function formLocate_(sh, labelCol, marker) {
  var lr = sh.getLastRow();
  var labels = sh.getRange(1, labelCol, lr, 1).getDisplayValues().map(function (x) { return String(x[0]).trim(); });
  var m = labels.indexOf(marker);
  return { labels: labels, markerRow: m > -1 ? m + 1 : -1 };
}

function formRead_(ss, tab, labelCol, valueCol, marker, tableRows) {
  var sh = sheet_(ss, tab);
  var f = formLocate_(sh, labelCol, marker);
  var end = f.markerRow > -1 ? f.markerRow - 1 : f.labels.length;
  var vals = sh.getRange(1, valueCol, end, 1).getDisplayValues();
  var dvs = sh.getRange(1, valueCol, end, 1).getDataValidations();
  var fields = {}, dropdowns = {};
  for (var i = 0; i < end; i++) {
    var lab = f.labels[i];
    if (!lab || fields.hasOwnProperty(lab)) continue;
    fields[lab] = vals[i][0];
    var l = listOf_(dvs[i][0]); if (l) dropdowns[lab] = l;
  }
  var headers = [], table = [];
  if (f.markerRow > -1) {
    var lc = sh.getLastColumn();
    headers = sh.getRange(f.markerRow, 1, 1, lc).getDisplayValues()[0].map(function (x) { return String(x).trim(); });
    var tv = sh.getRange(f.markerRow + 1, 1, tableRows, lc).getDisplayValues();
    tv.forEach(function (row) {
      var r = {};
      headers.forEach(function (h, j) { if (h) r[h] = row[j]; });
      table.push(r);
    });
  }
  return { fields: fields, dropdowns: dropdowns, table_headers: headers, table: table };
}

function formWrite_(ss, tab, labelCol, valueCol, marker, set, table, tableRows, guarded) {
  var sh = sheet_(ss, tab);
  var f = formLocate_(sh, labelCol, marker);
  var map = guarded ? mapping_(ss) : null;
  var plan = [];
  Object.keys(set || {}).forEach(function (lab) {
    var i = f.labels.indexOf(lab);
    if (i === -1 || (f.markerRow > -1 && i + 1 >= f.markerRow)) throw new Error('Tab "' + tab + '" không có ô "' + lab + '" ở cột ' + labelCol);
    var cell = sh.getRange(i + 1, valueCol);
    checkCell_(lab, String(set[lab]), cell.getFormula(), cell.getDataValidation(), tab);
    if (guarded) guardCheck_(map, lab, String(set[lab]));
    plan.push([cell, cellValue_(set[lab])]);
  });
  if (table) {
    if (f.markerRow === -1) throw new Error('Không thấy dòng tiêu đề bảng "' + marker + '"');
    if (table.length > tableRows) throw new Error('Bảng kế hoạch tối đa ' + tableRows + ' dòng');
    var lc = sh.getLastColumn();
    var headers = sh.getRange(f.markerRow, 1, 1, lc).getDisplayValues()[0].map(function (x) { return String(x).trim(); });
    table.forEach(function (r) { Object.keys(r).forEach(function (k) { if (headers.indexOf(k) === -1) throw new Error('Bảng kế hoạch không có cột "' + k + '"'); }); });
    var rng = sh.getRange(f.markerRow + 1, 1, tableRows, lc);
    var fs = rng.getFormulas(), dvs = rng.getDataValidations();
    var out = [];
    for (var i = 0; i < tableRows; i++) {
      var r = table[i] || {}, row = [];
      for (var j = 0; j < lc; j++) {
        var h = headers[j];
        if (fs[i][j]) {
          if (h && r[h]) throw new Error('CHẶN: "' + h + '" là cột công thức');
          row.push(fs[i][j]);
        } else {
          var v = h && r[h] !== undefined ? String(r[h]) : '';
          checkCell_(h, v, '', dvs[i][j], tab);
          row.push(cellValue_(v));
        }
      }
      out.push(row);
    }
    plan.push([rng, out, true]);
  }
  plan.forEach(function (p) { if (p[2]) p[0].setValues(p[1]); else p[0].setValue(p[1]); });
}

// ------------------------------------------------------------------ duyệt & nhật ký

function approve_(ss, req, n) {
  var log = req.log || {};
  var confirm = String(log['Lời xác nhận của người dùng'] || '').trim();
  if (!confirm) throw new Error('CHẶN: thiếu lời xác nhận của người dùng.');
  if (!ss.getSheetByName(req.logTab)) throw new Error('Chưa có tab "' + req.logTab + '" — chạy `sheet init --dong-y`.');
  (req.ops || []).forEach(function (op) {
    if (op.append) appendRows_(ss, op.title, op.id_col, op.append, '', 0, n, false);
    else if (op.form) formWrite_(ss, op.title, op.form.labelCol, op.form.valueCol, op.form.marker, op.set, op.table || null, req.tableRows || 50, false);
    else updateRow_(ss, op.title, op.id_col, op.id, op.set, n, false);
  });
  return appendRows_(ss, req.logTab, req.logIdCol, [log], 'LOG-', 4, 1, false)[0];
}

function ensureHidden_(ss, specs) {
  var created = [];
  (specs || []).forEach(function (s) {
    if (s.title !== CONFIG_TAB && s.title !== LOG_TAB) throw new Error('Chỉ được tạo tab ẩn ' + CONFIG_TAB + ' / ' + LOG_TAB);
    if (ss.getSheetByName(s.title)) return;
    var sh = ss.insertSheet(s.title, ss.getSheets().length);
    sh.getRange(1, 1, 1, s.headers.length).setValues([s.headers]).setFontWeight('bold');
    sh.setFrozenRows(1);
    sh.getRange(2, 1, sh.getMaxRows() - 1, s.headers.length).setNumberFormat('@');
    sh.hideSheet();
    created.push(s.title);
  });
  return created;
}

function configGet_(ss, key) {
  var sh = ss.getSheetByName(CONFIG_TAB);
  if (!sh || sh.getLastRow() < 2) return '';
  var v = sh.getRange(2, 1, sh.getLastRow() - 1, 2).getValues();
  for (var i = 0; i < v.length; i++) if (v[i][0] === key) return String(v[i][1]);
  return '';
}

function configSet_(ss, key, value) {
  var sh = ss.getSheetByName(CONFIG_TAB);
  if (!sh) {
    ensureHidden_(ss, [{ title: CONFIG_TAB, headers: ['Khoá', 'Giá trị', 'Ghi chú'] }]);
    sh = ss.getSheetByName(CONFIG_TAB);
  }
  var lr = sh.getLastRow();
  if (lr >= 2) {
    var keys = sh.getRange(2, 1, lr - 1, 1).getValues();
    for (var i = 0; i < keys.length; i++) if (keys[i][0] === key) { sh.getRange(i + 2, 2).setValue(String(value)); return; }
  }
  sh.getRange(lr + 1, 1, 1, 3).setValues([[key, String(value), '']]);
}

function brandFolder_(ss, sub) {
  var driveUrl = configGet_(ss, 'drive_url');
  var m = driveUrl && driveUrl.match(/folders\/([A-Za-z0-9_-]+)/);
  if (!m) return null;
  var root = DriveApp.getFolderById(m[1]);
  if (!sub) return root;
  var it = root.getFoldersByName(sub);
  return it.hasNext() ? it.next() : root.createFolder(sub);
}

function uploadFile_(ss, name, mime, data, folder) {
  var blob = Utilities.newBlob(Utilities.base64Decode(data), mime || 'application/octet-stream', name);
  var dest = brandFolder_(ss, folder || '06 Content tham khảo');
  if (!dest) throw new Error('Chưa có thư mục Drive của brand — menu Content Agent → Tạo thư mục Google Drive cho brand.');
  return dest.createFile(blob).getUrl();
}

function createDoc_(ss, name, text) {
  var doc = DocumentApp.create(name);
  doc.getBody().setText(text || '');
  doc.saveAndClose();
  var driveUrl = configGet_(ss, 'drive_url');
  var m = driveUrl && driveUrl.match(/folders\/([A-Za-z0-9_-]+)/);
  if (m) {
    try {
      var root = DriveApp.getFolderById(m[1]);
      var sub = root.getFoldersByName('05 Nội dung dài');
      DriveApp.getFileById(doc.getId()).moveTo(sub.hasNext() ? sub.next() : root);
    } catch (e) {}
  }
  return doc.getUrl();
}
