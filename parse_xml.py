import xml.etree.ElementTree as ET
import pandas as pd
import re

def extract_label(instance, group_name):
    for label in instance.findall('label'):
        group = label.find('group')
        text = label.find('text')
        if group is not None and text is not None and group.text == group_name:
            return text.text
    return None

def parse_score(score_text):
    if not score_text:
        return None, None
    try:
        m = re.search(r"(\d+)\D+(\d+)", str(score_text))
        if m:
            return int(m.group(1)), int(m.group(2))
    except:
        pass
    return None, None

def parse_xml(xml_file):
    tree = ET.parse(xml_file)
    root = tree.getroot()
    data = []

    for instance in root.findall('.//instance'):
        code = instance.find('code')
        if code is not None and 'Set' in code.text:
            row = {
                'From_Zone': extract_label(instance, 'From Zone'),
                'To_Zone': extract_label(instance, 'To Zone'),
                'Receive_Grade': extract_label(instance, 'Receive Grade'),
                'Rotation': extract_label(instance, 'PSU Rotation') or extract_label(instance, 'PU Rotation') or extract_label(instance, 'TMU Rotation'),
                'Score_Status': extract_label(instance, 'Score Status'),
                'Phase': extract_label(instance, 'Phase'),
                'Set_Number': extract_label(instance, 'Set'),
                'Game_Score': extract_label(instance, 'Game Score'),
                'Team_Name': extract_label(instance, 'Team Name'),
                'Setter_Name': extract_label(instance, 'PU Player Name') or extract_label(instance, 'PSU Player Name') or extract_label(instance, 'TMU Player Name'),
                'Attacker_Name': extract_label(instance, 'Attacker'),
                'Setter_Location': extract_label(instance, 'Zone'),
            }

            # Parse game score
            a, b = parse_score(row['Game_Score'])
            row['Game_Score_A'] = a
            row['Game_Score_B'] = b

            if row['To_Zone'] and row['From_Zone']:
                data.append(row)

    return pd.DataFrame(data)

def load_files(file_list):
    dfs = []
    for f in file_list:
        try:
            df = parse_xml(f)
            dfs.append(df)
        except Exception as e:
            print(f'Error parsing {f}: {e}')

    if dfs:
        return pd.concat(dfs, ignore_index=True)
    return None

# For compatibility with old notebook
load_multiple_files = load_files
