import wx
from ui.main_window import FenetrePrincipale

if __name__=="__main__":
    app=wx.App()
    FenetrePrincipale().Show()
    app.MainLoop()