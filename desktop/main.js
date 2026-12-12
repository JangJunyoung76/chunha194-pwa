// Eastern Overlord 맥 앱: 게임 파일(game/)을 앱 안에 넣고 app:// 주소로 띄운다.
// 고정된 주소를 쓰기 때문에 세이브(localStorage)가 앱을 옮기거나 업데이트해도 유지된다.
const { app, BrowserWindow, Menu, protocol, net, shell, dialog } = require('electron');
const path = require('path');
const { pathToFileURL } = require('url');

protocol.registerSchemesAsPrivileged([
  { scheme: 'app', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true } }
]);

const ROOT = path.join(__dirname, 'game');

function serve() {
  protocol.handle('app', req => {
    const u = new URL(req.url);
    let p = decodeURIComponent(u.pathname);
    if (p === '/' || p === '') p = '/index.html';
    const file = path.normalize(path.join(ROOT, p));
    if (!file.startsWith(ROOT)) return new Response('Not found', { status: 404 });
    return net.fetch(pathToFileURL(file).toString());
  });
}

function menu() {
  const tpl = [
    { label: app.name, submenu: [
      { role: 'about', label: 'Eastern Overlord 정보' },
      { type: 'separator' },
      { role: 'hide', label: 'Eastern Overlord 가리기' },
      { role: 'hideOthers', label: '기타 가리기' },
      { role: 'unhide', label: '모두 보기' },
      { type: 'separator' },
      { role: 'quit', label: 'Eastern Overlord 종료' }
    ]},
    { label: '편집', submenu: [
      { role: 'undo', label: '실행 취소' }, { role: 'redo', label: '다시 실행' }, { type: 'separator' },
      { role: 'cut', label: '오려두기' }, { role: 'copy', label: '복사하기' }, { role: 'paste', label: '붙여넣기' }, { role: 'selectAll', label: '전체 선택' }
    ]},
    { label: '보기', submenu: [
      { role: 'togglefullscreen', label: '전체 화면' },
      { type: 'separator' },
      { role: 'resetZoom', label: '실제 크기' },
      { role: 'zoomIn', label: '크게' },
      { role: 'zoomOut', label: '작게' },
      { type: 'separator' },
      { role: 'reload', label: '새로 고침' }
    ]},
    { label: '윈도우', role: 'windowMenu', submenu: [
      { role: 'minimize', label: '최소화' }, { role: 'zoom', label: '확대/축소' }, { role: 'close', label: '닫기' }
    ]}
  ];
  Menu.setApplicationMenu(Menu.buildFromTemplate(tpl));
}

function createWindow() {
  const win = new BrowserWindow({
    width: 1280, height: 800, minWidth: 900, minHeight: 600,
    title: 'Eastern Overlord', backgroundColor: '#17181b', show: false,
    webPreferences: { contextIsolation: true, sandbox: true, spellcheck: false }
  });
  win.once('ready-to-show', () => win.show());
  // 바깥 링크는 기본 브라우저로
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:/.test(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (e, url) => {
    if (!url.startsWith('app://')) { e.preventDefault(); if (/^https?:/.test(url)) shell.openExternal(url); }
  });
  // 세이브 내보내기: 저장 위치를 고르게 한다
  win.webContents.session.on('will-download', (e, item) => {
    item.setSaveDialogOptions({ title: '세이브 파일 저장', defaultPath: path.join(app.getPath('documents'), item.getFilename()) });
  });
  win.loadURL('app://game/index.html');
  return win;
}

app.setName('Eastern Overlord');
app.setAboutPanelOptions({ applicationName: 'Eastern Overlord', applicationVersion: app.getVersion(), copyright: 'JangJunyoung76' });
app.whenReady().then(() => {
  serve(); menu(); createWindow();
  app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});
app.on('window-all-closed', () => app.quit());
