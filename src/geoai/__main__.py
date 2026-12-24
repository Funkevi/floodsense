import sys,threading
from .paths import safe
args=sys.argv[1:]
if args==['pilot']:
    from .pilot import build
    build()
elif args==['evaluation-audit']:
    from .evaluation import publish
    publish()
elif args==['network']:
    from .network import publish
    publish()
elif args==['research']:
    from .research import run
    run()
elif args==['check']:
    from .service import latest,bundled
    from .pilot import names
    from PySide6.QtWebEngineWidgets import QWebEngineView
    state=latest()
    if not state or not bundled('web/index.html').exists():raise ValueError('No verified run or frontend')
    print(state[0]['run'],len(state[0]['features']))
elif args==['serve']:
    from .service import server
    http,url=server()
    print(url,flush=True)
    try:threading.Event().wait()
    except KeyboardInterrupt:http.shutdown()
elif args in (['desktop'],['capture']):
    from .desktop import launch
    sys.exit(launch(args==['capture']))
elif args==['test']:
    import unittest
    unittest.main(module=None,argv=['test','discover','-s','tests'])
else:raise SystemExit('Use pilot, network, research, evaluation-audit, serve, desktop, capture or test')




