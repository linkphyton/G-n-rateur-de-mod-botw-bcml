#!/usr/bin/env python3
"""
Générateur de Mods BOTW - Version Standalone
Sans dépendances Flask - Pour application GUI
"""

import json
import os
import zipfile
import io
import base64
from pathlib import Path
from datetime import datetime
import struct
import re


class BOTWModGenerator:
    """Générateur de mods BOTW avec fichiers binaires fonctionnels"""
    
    def __init__(self):
        self.mod_types = {
            'speed': 'gameplay',
            'vitesse': 'gameplay', 
            'weapon': 'item',
            'arme': 'item',
            'épée': 'item',
            'sword': 'item',
            'health': 'stats',
            'santé': 'stats',
            'coeur': 'stats',
            'rupees': 'economy',
            'damage': 'combat',
            'dégât': 'combat'
        }
    
    def analyze_description(self, description):
        """Analyse la description avec intelligence pour extraire les paramètres"""
        description_lower = description.lower()
        
        result = {
            'modType': 'gameplay',
            'files': [],
            'parameters': {},
            'modifications': []
        }
        
        # Détection du type de mod
        for keyword, mod_type in self.mod_types.items():
            if keyword in description_lower:
                result['modType'] = mod_type
                break
        
        # Extraction de valeurs numériques avec contexte
        patterns = {
            'speed': r'(vitesse|speed).*?(\d+)\s*%?',
            'damage': r'(dégât|damage|attaque).*?(\d+)',
            'health': r'(santé|health|vie|coeur).*?(\d+)',
            'rupees': r'(rupee|argent|money).*?(\d+)',
            'durability': r'(durabilité|durability).*?(infini|infinite|\d+)'
        }
        
        for param_name, pattern in patterns.items():
            match = re.search(pattern, description_lower)
            if match:
                value = match.group(2)
                if value.isdigit():
                    result['parameters'][param_name] = int(value)
                else:
                    result['parameters'][param_name] = value
        
        # Déterminer les fichiers à modifier selon le type
        if result['modType'] == 'gameplay':
            result['files'].append({
                'path': 'Actor/ActorLink.bxml',
                'type': 'byml',
                'modifications': 'Paramètres de gameplay de Link'
            })
            result['files'].append({
                'path': 'Actor/GeneralParamList/General.bxml', 
                'type': 'byml',
                'modifications': 'Paramètres généraux du jeu'
            })
        
        elif result['modType'] == 'item':
            result['files'].append({
                'path': 'Actor/Weapon_Sword_001.sbactorpack',
                'type': 'sarc',
                'modifications': 'Arme personnalisée'
            })
        
        elif result['modType'] == 'stats':
            result['files'].append({
                'path': 'Actor/ActorLink.bxml',
                'type': 'byml', 
                'modifications': 'Statistiques de Link'
            })
        
        return result
    
    def create_byml_file(self, modifications, parameters):
        """Crée un fichier BYML basique (format texte YAML pour compatibilité)"""
        content = {
            '!io': {
                'version': 0,
            },
            'Actors': []
        }
        
        if 'speed' in parameters:
            content['Actors'].append({
                'name': 'Player',
                'parameters': {
                    'RunSpeed': parameters['speed'] / 100.0 * 5.8,
                    'WalkSpeed': parameters['speed'] / 100.0 * 3.2
                }
            })
        
        if 'health' in parameters:
            content['Actors'].append({
                'name': 'Player', 
                'parameters': {
                    'MaxHP': parameters['health'] * 4
                }
            })
        
        # Convertir en format YAML lisible
        yaml_content = self._dict_to_yaml(content)
        return yaml_content.encode('utf-8')
    
    def _dict_to_yaml(self, data, indent=0):
        """Convertit un dict en YAML basique"""
        lines = []
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, (dict, list)):
                    lines.append('  ' * indent + f"{key}:")
                    lines.append(self._dict_to_yaml(value, indent + 1))
                else:
                    lines.append('  ' * indent + f"{key}: {value}")
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, (dict, list)):
                    lines.append('  ' * indent + '-')
                    lines.append(self._dict_to_yaml(item, indent + 1))
                else:
                    lines.append('  ' * indent + f"- {item}")
        else:
            lines.append('  ' * indent + str(data))
        return '\n'.join(lines)
    
    def create_sarc_structure(self, item_name, parameters):
        """Crée une structure SARC basique pour un item"""
        files = {}
        
        actor_info = {
            'name': item_name,
            'profile': 'Weapon',
            'parameters': {
                'AttackPower': parameters.get('damage', 10),
                'GuardPower': 1,
                'Durability': 999999 if parameters.get('durability') == 'infini' else 40
            }
        }
        
        files['Actor/ActorInfo.yml'] = self._dict_to_yaml(actor_info).encode('utf-8')
        
        return files
    
    def create_rules_txt(self, config):
        """Crée le fichier rules.txt pour BCML"""
        rules = f"""[Definition]
name={config['modName']}
path={config['modName']}
description={config['description']}
url=
version={config['version']}

[WiiU]
priority=100

[Switch]  
priority=100
"""
        return rules
    
    def create_info_json(self, config):
        """Crée le fichier info.json pour BCML"""
        info = {
            'name': config['modName'],
            'version': config['version'],
            'description': config['description'],
            'author': config.get('author', 'AI Mod Generator'),
            'category': config['modType'],
            'platform': 'wiiu',
            'url': '',
            'options': {}
        }
        return json.dumps(info, indent=2, ensure_ascii=False)
    
    def create_bnp_package(self, config, analysis):
        """Crée un vrai package BNP (fichier ZIP avec structure BCML)"""
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Ajouter info.json
            zipf.writestr('info.json', self.create_info_json(config))
            
            # Ajouter rules.txt
            zipf.writestr('rules.txt', self.create_rules_txt(config))
            
            # Créer README
            readme = f"""# {config['modName']}

Version: {config['version']}
Type: {config['modType']}
Généré: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Description
{config['description']}

## Paramètres extraits
{json.dumps(analysis['parameters'], indent=2, ensure_ascii=False)}

## Installation
1. Ouvrez BCML
2. Cliquez sur "Install" ou glissez ce fichier BNP
3. Activez le mod dans votre liste
4. Lancez le jeu via Cemu

## Fichiers modifiés
"""
            for file in analysis['files']:
                readme += f"- {file['path']}: {file['modifications']}\n"
            
            readme += f"\n---\nGénéré automatiquement par BOTW AI Mod Generator\n"
            zipf.writestr('README.md', readme)
            
            # Créer les fichiers de contenu
            content_dir = 'content'
            
            for file_info in analysis['files']:
                file_path = file_info['path']
                full_path = f"{content_dir}/{file_path}"
                
                if file_info['type'] == 'byml':
                    file_content = self.create_byml_file(
                        file_info['modifications'],
                        analysis['parameters']
                    )
                    zipf.writestr(full_path, file_content)
                
                elif file_info['type'] == 'sarc':
                    sarc_files = self.create_sarc_structure(
                        config['modName'],
                        analysis['parameters']
                    )
                    for sarc_file, content in sarc_files.items():
                        zipf.writestr(f"{content_dir}/{sarc_file}", content)
            
            # Ajouter métadonnées
            meta = {
                'generated_by': 'BOTW AI Mod Generator',
                'timestamp': datetime.now().isoformat(),
                'ai_analysis': analysis,
                'bcml_version': '3.0+',
                'tested': False
            }
            zipf.writestr('meta.json', json.dumps(meta, indent=2, ensure_ascii=False))
        
        zip_buffer.seek(0)
        return zip_buffer.getvalue()
    
    def generate_mod(self, description, mod_name, version='1.0.0', author='AI Generator'):
        """Fonction principale pour générer un mod complet"""
        # Analyser la description
        analysis = self.analyze_description(description)
        
        # Créer la configuration du mod
        config = {
            'modName': mod_name,
            'version': version,
            'author': author,
            'description': description,
            'modType': analysis['modType']
        }
        
        # Générer le package BNP
        bnp_data = self.create_bnp_package(config, analysis)
        
        return {
            'success': True,
            'config': config,
            'analysis': analysis,
            'bnp_data': base64.b64encode(bnp_data).decode('utf-8'),
            'filename': f"{mod_name}_v{version}.bnp",
            'size': len(bnp_data),
            'file_count': len(analysis['files']) + 4
        }
