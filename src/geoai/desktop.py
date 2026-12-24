import os,sys
from .paths import safe
from .service import server

def launch(capture=False):
    for key,folder in [('QTWEBENGINE_CHROMIUM_FLAGS','--disable-gpu --disable-background-networking --disable-component-update --disable-breakpad --disable-logging --disable-crash-reporter'),('QT_ENABLE_SHADER_DISK_CACHE','0'),('QT_QUICK_BACKEND','software')]:
        os.environ[key]=folder
    os.environ['QTWEBENGINE_CHROMIUM_FLAGS']+=' --user-data-dir="'+str(safe('runtime/chromium'))+'" --disk-cache-dir="'+str(safe('runtime/webcache'))+'"'
    from PySide6.QtCore import QUrl,QTimer,QCoreApplication
    from PySide6.QtWidgets import QApplication
    from PySide6.QtWebEngineCore import QWebEngineProfile,QWebEnginePage,QWebEngineUrlRequestInterceptor,QWebEngineSettings
    from PySide6.QtWebEngineWidgets import QWebEngineView
    http,url=server()
    app=QApplication(['FloodSense'])
    app.setApplicationName('FloodSense')
    class Restrict(QWebEngineUrlRequestInterceptor):
        def interceptRequest(self,info):
            if not info.requestUrl().toString().startswith(url):info.block(True)
    guard=Restrict()
    profile=QWebEngineProfile(app)
    profile.setPersistentStoragePath(str(safe('runtime/profile')))
    profile.setCachePath(str(safe('runtime/cache')))
    profile.setUrlRequestInterceptor(guard)
    profile.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled,False)
    from PySide6.QtGui import QIcon
    from .service import bundled
    app.setWindowIcon(QIcon(str(bundled('web/FloodSense.ico'))))
    view=QWebEngineView()
    page=QWebEnginePage(profile,view)
    from .scheme import follow_device_theme
    follow_device_theme(app,page)
    view.setPage(page)
    view.setWindowTitle('FloodSense')
    view.resize(1320,850)
    view.show()
    if capture and os.environ.get('FLOOD_VERIFY')=='1':
        print('Initial project preference',safe('runtime/theme.txt').read_text(),flush=True)
    if capture:
        out=safe('docs/images')
        out.mkdir(exist_ok=True)
        from .service import theme
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        initial=theme()
        switch=lambda mode:"$('theme').value='"+mode+"';$('theme').onchange()"
        steps=iter([('overview',switch('light')),('dark',switch('dark')),('comparison',"$('compare').click();$('split').value=40;$('split').oninput()"),('unresolved',"$('next').click()"),('paired',"$('compare').click();$('reset').click();"+switch('light')),('input',"$('source').click()"),('crossing',"$('close').click();$('list').firstChild.click()"),('building',"$('filter').value='building';$('filter').onchange()"),('exports',"$('exports').click()"),('narrow',"$('close').click()"),('zoomed',switch('dark')),('restored',switch(initial))])
        def snap(name):
            if not view.grab().save(str(safe('docs/images/'+name+'.png'))):app.exit(2);return
            page.runJavaScript("[document.documentElement.dataset.theme,getComputedStyle(document.body).backgroundColor,innerWidth,document.documentElement.scrollWidth,document.getElementById('details').textContent,document.getElementById('zoom').textContent].join('|')",lambda result:print(name,result,flush=True))
            advance()
        def advance():
            step=next(steps,None)
            if not step:
                app.exit(0 if theme()==initial else 4)
                return
            name,js=step
            if name=='narrow':view.resize(359,810)
            if name=='zoomed':
                view.resize(1280,820)
                view.setZoomFactor(2)
            if name=='restored':view.setZoomFactor(1)
            if name=='comparison':
                def test_slider(focused):
                    if not focused:
                        app.exit(6)
                        return
                    QTest.keyClick(view.focusProxy() or view, Qt.Key.Key_Right)
                    def finish(value):
                        if value!='41':
                            app.exit(7)
                            return
                        print('Comparison slider Right arrow advanced to 41%',flush=True)
                        snap(name)
                    QTimer.singleShot(750,lambda:page.runJavaScript("$('split').value",finish))
                page.runJavaScript(js+";$('split').focus();document.activeElement===$('split')",test_slider)
            else:
                page.runJavaScript(js)
                QTimer.singleShot(750,lambda:snap(name))
        def wait():
            page.runJavaScript('document.body.dataset.ready',lambda v:advance() if v=='yes' else QTimer.singleShot(300,wait))
        QTimer.singleShot(1200,wait)
        QTimer.singleShot(30000,lambda:app.exit(3))
    view.load(QUrl(url))
    code=app.exec()
    http.shutdown()
    view.close()
    import shiboken6
    shiboken6.delete(view)
    shiboken6.delete(profile)
    return code









