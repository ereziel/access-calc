import wx
from services.calculate import calculer

class FenetrePrincipale(wx.Frame):
    def __init__(self):
        super().__init__(None, title="Calculatrice – Radians", size=(600, 400))
        self.degres = False

        panneau = wx.Panel(self)

        # Le StaticText placé juste avant le champ sert d'étiquette pour NVDA
        wx.StaticText(panneau, label="&Expression :")
        self.champ = wx.TextCtrl(panneau, style=wx.TE_PROCESS_ENTER)

        wx.StaticText(panneau, label="&Historique :")
        self.historique = wx.TextCtrl(panneau, style=wx.TE_MULTILINE | wx.TE_READONLY)

        sizer = wx.BoxSizer(wx.VERTICAL)
        for enfant in panneau.GetChildren():
            sizer.Add(enfant, 0 if isinstance(enfant, wx.StaticText) else 1,
                      wx.EXPAND | wx.ALL, 5)
        panneau.SetSizer(sizer)

        self.champ.Bind(wx.EVT_TEXT_ENTER, self.sur_entree)

        # Ctrl+D : basculer degrés / radians
        id_mode = wx.NewIdRef()
        self.Bind(wx.EVT_MENU, self.basculer_mode, id=id_mode)
        self.SetAcceleratorTable(wx.AcceleratorTable(
            [(wx.ACCEL_CTRL, ord("D"), id_mode)]))

        self.champ.SetFocus()

    def sur_entree(self, event):
        texte = self.champ.GetValue().strip()
        if not texte:
            return
        try:
            exact, decimal = calculer(texte, self.degres)   # ta fonction SymPy
            resultat = f"{exact} ({decimal:.10g})" if exact != decimal else f"{decimal:.10g}"
        except Exception as e:
            resultat = f"Erreur : {e}"
        mode = "DEG" if self.degres else "RAD"
        self.historique.AppendText(f"{texte} [{mode}] = {resultat}\n")
        annoncer(resultat)

    def basculer_mode(self, event):
        self.degres = not self.degres
        nom = "Degrés" if self.degres else "Radians"
        self.SetTitle(f"Calculatrice – {nom}")
        annoncer(f"Mode {nom.lower()}")


def annoncer(texte):
    try:
        from accessible_output2.outputs.auto import Auto
        Auto().speak(texte, interrupt=True)
    except Exception:
        pass   # pas de lecteur d'écran détecté : le texte est quand même dans l'historique