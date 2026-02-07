#!/usr/bin/env python3
"""
Générateur de Mods BOTW - Application Windows Standalone
Interface graphique avec Tkinter - Pas besoin de serveur web !
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import json
import os
import zipfile
import io
import base64
from pathlib import Path
from datetime import datetime
import threading
import webbrowser


class BOTWModGeneratorGUI:
    """Application Windows pour générer des mods BOTW"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎮 Générateur de Mods BOTW - v2.0")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Importer le générateur
        from botw_mod_generator_standalone import BOTWModGenerator
        self.generator = BOTWModGenerator()
        
        self.current_mod_data = None
        
        # Configurer les styles
        self.setup_styles()
        
        # Créer l'interface
        self.create_gui()
        
        # Centrer la fenêtre
        self.center_window()
    
    def setup_styles(self):
        """Configure les styles de l'interface"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Couleurs
        bg_color = "#1e1e2e"
        fg_color = "#cdd6f4"
        accent_color = "#89b4fa"
        
        # Style pour les frames
        style.configure("Main.TFrame", background=bg_color)
        style.configure("Card.TFrame", background="#313244", relief="raised")
        
        # Style pour les labels
        style.configure("Title.TLabel", background=bg_color, foreground=accent_color, 
                       font=("Segoe UI", 20, "bold"))
        style.configure("Subtitle.TLabel", background=bg_color, foreground=fg_color, 
                       font=("Segoe UI", 10))
        style.configure("Label.TLabel", background="#313244", foreground=fg_color, 
                       font=("Segoe UI", 9))
        
        # Style pour les boutons
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))
        style.configure("Success.TButton", font=("Segoe UI", 10, "bold"))
    
    def center_window(self):
        """Centre la fenêtre sur l'écran"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_gui(self):
        """Crée l'interface graphique complète"""
        # Frame principal
        main_frame = ttk.Frame(self.root, style="Main.TFrame", padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        self.create_header(main_frame)
        
        # Card pour les inputs
        input_card = ttk.Frame(main_frame, style="Card.TFrame", padding=15)
        input_card.pack(fill=tk.BOTH, pady=(10, 5))
        
        self.create_input_section(input_card)
        
        # Card pour les options
        options_card = ttk.Frame(main_frame, style="Card.TFrame", padding=15)
        options_card.pack(fill=tk.X, pady=5)
        
        self.create_options_section(options_card)
        
        # Boutons d'action
        self.create_buttons(main_frame)
        
        # Console
        console_card = ttk.Frame(main_frame, style="Card.TFrame", padding=10)
        console_card.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.create_console(console_card)
        
        # Status bar
        self.create_statusbar(main_frame)
    
    def create_header(self, parent):
        """Crée l'en-tête de l'application"""
        header_frame = ttk.Frame(parent, style="Main.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        title = ttk.Label(header_frame, text="🎮 Générateur de Mods BOTW", 
                         style="Title.TLabel")
        title.pack()
        
        subtitle = ttk.Label(header_frame, 
                            text="Créez des mods fonctionnels pour BCML/Cemu en quelques clics",
                            style="Subtitle.TLabel")
        subtitle.pack()
    
    def create_input_section(self, parent):
        """Crée la section de saisie de description"""
        label = ttk.Label(parent, text="📝 Description du mod :", style="Label.TLabel")
        label.pack(anchor=tk.W, pady=(0, 5))
        
        self.description_text = scrolledtext.ScrolledText(
            parent, height=4, font=("Consolas", 10),
            bg="#45475a", fg="#cdd6f4", insertbackground="#cdd6f4",
            relief="flat", borderwidth=5
        )
        self.description_text.pack(fill=tk.BOTH, pady=(0, 10))
        
        # Placeholder
        placeholder = "Exemple: Augmenter la vitesse de Link de 150%, créer une épée avec 200 dégâts et durabilité infinie"
        self.description_text.insert("1.0", placeholder)
        self.description_text.config(fg="#6c7086")
        
        def on_focus_in(event):
            if self.description_text.get("1.0", tk.END).strip() == placeholder:
                self.description_text.delete("1.0", tk.END)
                self.description_text.config(fg="#cdd6f4")
        
        def on_focus_out(event):
            if not self.description_text.get("1.0", tk.END).strip():
                self.description_text.insert("1.0", placeholder)
                self.description_text.config(fg="#6c7086")
        
        self.description_text.bind("<FocusIn>", on_focus_in)
        self.description_text.bind("<FocusOut>", on_focus_out)
        
        # Exemples rapides
        examples_frame = ttk.Frame(parent, style="Card.TFrame")
        examples_frame.pack(fill=tk.X)
        
        ttk.Label(examples_frame, text="💡 Exemples rapides:", 
                 style="Label.TLabel").pack(side=tk.LEFT, padx=(0, 10))
        
        examples = [
            ("⚡ Vitesse +150%", "Augmenter la vitesse de Link de 150%"),
            ("⚔️ Super arme", "Créer une épée avec 200 dégâts et durabilité infinie"),
            ("❤️ 30 coeurs", "Augmenter la santé de Link à 30 coeurs"),
        ]
        
        for label, desc in examples:
            btn = ttk.Button(examples_frame, text=label, 
                           command=lambda d=desc: self.set_description(d))
            btn.pack(side=tk.LEFT, padx=2)
    
    def create_options_section(self, parent):
        """Crée la section des options"""
        options_grid = ttk.Frame(parent, style="Card.TFrame")
        options_grid.pack(fill=tk.X)
        
        # Nom du mod
        ttk.Label(options_grid, text="Nom du mod:", style="Label.TLabel").grid(
            row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.mod_name_var = tk.StringVar(value="CustomMod")
        mod_name_entry = ttk.Entry(options_grid, textvariable=self.mod_name_var, width=20)
        mod_name_entry.grid(row=0, column=1, sticky=tk.W)
        
        # Version
        ttk.Label(options_grid, text="Version:", style="Label.TLabel").grid(
            row=0, column=2, sticky=tk.W, padx=(20, 10))
        self.version_var = tk.StringVar(value="1.0.0")
        version_entry = ttk.Entry(options_grid, textvariable=self.version_var, width=10)
        version_entry.grid(row=0, column=3, sticky=tk.W)
        
        # Auteur
        ttk.Label(options_grid, text="Auteur:", style="Label.TLabel").grid(
            row=0, column=4, sticky=tk.W, padx=(20, 10))
        self.author_var = tk.StringVar(value="AI Generator")
        author_entry = ttk.Entry(options_grid, textvariable=self.author_var, width=15)
        author_entry.grid(row=0, column=5, sticky=tk.W)
    
    def create_buttons(self, parent):
        """Crée les boutons d'action"""
        buttons_frame = ttk.Frame(parent, style="Main.TFrame")
        buttons_frame.pack(fill=tk.X, pady=10)
        
        # Analyser
        self.analyze_btn = tk.Button(
            buttons_frame, text="🔍 Analyser la Description",
            command=self.analyze_mod, bg="#f9e2af", fg="#1e1e2e",
            font=("Segoe UI", 10, "bold"), relief="flat", 
            cursor="hand2", padx=20, pady=10
        )
        self.analyze_btn.pack(side=tk.LEFT, padx=5)
        
        # Générer
        self.generate_btn = tk.Button(
            buttons_frame, text="✨ Générer le Mod BNP",
            command=self.generate_mod, bg="#89b4fa", fg="#1e1e2e",
            font=("Segoe UI", 11, "bold"), relief="flat",
            cursor="hand2", padx=30, pady=12
        )
        self.generate_btn.pack(side=tk.LEFT, padx=5)
        
        # Télécharger (caché initialement)
        self.download_btn = tk.Button(
            buttons_frame, text="📥 Télécharger le Mod",
            command=self.download_mod, bg="#a6e3a1", fg="#1e1e2e",
            font=("Segoe UI", 10, "bold"), relief="flat",
            cursor="hand2", padx=20, pady=10
        )
        self.download_btn.pack(side=tk.LEFT, padx=5)
        self.download_btn.pack_forget()  # Masquer initialement
        
        # Ouvrir dossier
        open_folder_btn = tk.Button(
            buttons_frame, text="📁 Dossier Mods",
            command=self.open_mods_folder, bg="#585b70", fg="#cdd6f4",
            font=("Segoe UI", 9), relief="flat", cursor="hand2", padx=15, pady=10
        )
        open_folder_btn.pack(side=tk.RIGHT, padx=5)
    
    def create_console(self, parent):
        """Crée la console de sortie"""
        ttk.Label(parent, text="📊 Console de génération:", 
                 style="Label.TLabel").pack(anchor=tk.W, pady=(0, 5))
        
        self.console = scrolledtext.ScrolledText(
            parent, height=12, font=("Consolas", 9),
            bg="#1e1e2e", fg="#cdd6f4", insertbackground="#cdd6f4",
            relief="flat", state=tk.DISABLED
        )
        self.console.pack(fill=tk.BOTH, expand=True)
        
        # Tags pour les couleurs
        self.console.tag_config("info", foreground="#89b4fa")
        self.console.tag_config("success", foreground="#a6e3a1")
        self.console.tag_config("error", foreground="#f38ba8")
        self.console.tag_config("warning", foreground="#f9e2af")
    
    def create_statusbar(self, parent):
        """Crée la barre de status"""
        self.status_var = tk.StringVar(value="Prêt à générer des mods")
        status_label = ttk.Label(parent, textvariable=self.status_var, 
                                style="Subtitle.TLabel", relief=tk.SUNKEN)
        status_label.pack(fill=tk.X, pady=(5, 0))
    
    def set_description(self, text):
        """Définit la description du mod"""
        self.description_text.delete("1.0", tk.END)
        self.description_text.insert("1.0", text)
        self.description_text.config(fg="#cdd6f4")
    
    def log(self, message, tag="info"):
        """Ajoute un message à la console"""
        self.console.config(state=tk.NORMAL)
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.console.insert(tk.END, f"[{timestamp}] {message}\n", tag)
        self.console.see(tk.END)
        self.console.config(state=tk.DISABLED)
    
    def analyze_mod(self):
        """Analyse la description du mod"""
        description = self.description_text.get("1.0", tk.END).strip()
        
        if not description or description.startswith("Exemple:"):
            messagebox.showwarning("Attention", "Veuillez entrer une description du mod!")
            return
        
        self.log("Analyse de la description en cours...", "info")
        self.status_var.set("Analyse...")
        
        def analyze_thread():
            try:
                analysis = self.generator.analyze_description(description)
                
                self.root.after(0, lambda: self.log(f"✓ Type de mod détecté: {analysis['modType']}", "success"))
                
                if analysis['parameters']:
                    self.root.after(0, lambda: self.log(
                        f"  Paramètres: {json.dumps(analysis['parameters'], ensure_ascii=False)}", "info"))
                
                if analysis['files']:
                    self.root.after(0, lambda: self.log(
                        f"  Fichiers à modifier: {len(analysis['files'])}", "info"))
                    for file in analysis['files']:
                        self.root.after(0, lambda f=file: self.log(
                            f"    - {f['path']} ({f['type']})", "info"))
                
                self.root.after(0, lambda: self.status_var.set("Analyse terminée"))
                
            except Exception as e:
                self.root.after(0, lambda: self.log(f"❌ Erreur: {str(e)}", "error"))
                self.root.after(0, lambda: self.status_var.set("Erreur d'analyse"))
        
        threading.Thread(target=analyze_thread, daemon=True).start()
    
    def generate_mod(self):
        """Génère le mod complet"""
        description = self.description_text.get("1.0", tk.END).strip()
        mod_name = self.mod_name_var.get().strip()
        version = self.version_var.get().strip()
        author = self.author_var.get().strip()
        
        if not description or description.startswith("Exemple:"):
            messagebox.showwarning("Attention", "Veuillez entrer une description du mod!")
            return
        
        if not mod_name:
            mod_name = "CustomMod"
        
        self.log("=" * 60, "info")
        self.log("Génération du mod en cours...", "info")
        self.log(f"Nom: {mod_name} | Version: {version}", "info")
        
        self.status_var.set("Génération en cours...")
        self.generate_btn.config(state=tk.DISABLED)
        
        def generate_thread():
            try:
                # Générer le mod
                result = self.generator.generate_mod(description, mod_name, version, author)
                
                if result['success']:
                    self.current_mod_data = result
                    
                    self.root.after(0, lambda: self.log("✓ Analyse terminée", "success"))
                    self.root.after(0, lambda: self.log(f"  Type: {result['config']['modType']}", "info"))
                    self.root.after(0, lambda: self.log(f"  Fichiers: {result['file_count']}", "info"))
                    self.root.after(0, lambda: self.log(f"  Taille: {result['size'] / 1024:.2f} KB", "info"))
                    
                    if result['analysis']['parameters']:
                        self.root.after(0, lambda: self.log(
                            f"  Paramètres: {json.dumps(result['analysis']['parameters'], ensure_ascii=False)}", 
                            "info"))
                    
                    self.root.after(0, lambda: self.log("✓ Package BNP créé avec succès!", "success"))
                    self.root.after(0, lambda: self.log("Prêt au téléchargement!", "success"))
                    
                    # Afficher le bouton de téléchargement
                    self.root.after(0, lambda: self.download_btn.pack(side=tk.LEFT, padx=5))
                    self.root.after(0, lambda: self.status_var.set(f"Mod généré: {result['filename']}"))
                    
                    self.root.after(0, lambda: messagebox.showinfo(
                        "Succès", 
                        f"Mod généré avec succès!\n\n{result['filename']}\n{result['size'] / 1024:.2f} KB"
                    ))
                else:
                    raise Exception("Échec de la génération")
                    
            except Exception as e:
                self.root.after(0, lambda: self.log(f"❌ ERREUR: {str(e)}", "error"))
                self.root.after(0, lambda: self.status_var.set("Erreur de génération"))
                self.root.after(0, lambda: messagebox.showerror("Erreur", f"Erreur: {str(e)}"))
            
            finally:
                self.root.after(0, lambda: self.generate_btn.config(state=tk.NORMAL))
        
        threading.Thread(target=generate_thread, daemon=True).start()
    
    def download_mod(self):
        """Télécharge le mod généré"""
        if not self.current_mod_data:
            messagebox.showwarning("Attention", "Aucun mod généré!")
            return
        
        # Demander où sauvegarder
        default_name = self.current_mod_data['filename']
        filepath = filedialog.asksaveasfilename(
            defaultextension=".bnp",
            initialfile=default_name,
            filetypes=[("BNP Files", "*.bnp"), ("All Files", "*.*")]
        )
        
        if filepath:
            try:
                # Décoder et sauvegarder
                bnp_bytes = base64.b64decode(self.current_mod_data['bnp_data'])
                
                with open(filepath, 'wb') as f:
                    f.write(bnp_bytes)
                
                self.log(f"✓ Mod sauvegardé: {filepath}", "success")
                self.log("Installez maintenant avec BCML!", "warning")
                self.status_var.set(f"Mod sauvegardé: {os.path.basename(filepath)}")
                
                # Demander si on ouvre le dossier
                if messagebox.askyesno("Succès", 
                    f"Mod sauvegardé!\n\n{filepath}\n\nOuvrir le dossier?"):
                    folder = os.path.dirname(filepath)
                    os.startfile(folder)
                
            except Exception as e:
                self.log(f"❌ Erreur de sauvegarde: {str(e)}", "error")
                messagebox.showerror("Erreur", f"Impossible de sauvegarder: {str(e)}")
    
    def open_mods_folder(self):
        """Ouvre le dossier Mods"""
        mods_folder = os.path.join(os.path.expanduser("~"), "Documents", "BOTW_Mods")
        
        if not os.path.exists(mods_folder):
            os.makedirs(mods_folder)
            self.log(f"✓ Dossier créé: {mods_folder}", "success")
        
        os.startfile(mods_folder)


def main():
    """Point d'entrée de l'application"""
    root = tk.Tk()
    app = BOTWModGeneratorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
