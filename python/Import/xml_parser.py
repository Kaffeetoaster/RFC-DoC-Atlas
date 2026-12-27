import xml.etree.ElementTree as ET

import config

from PIL import Image
from pathlib import Path
import logging

logger = logging.getLogger(__name__)




def strip_namespace(tag):
    return tag.split('}', 1)[-1] if '}' in tag else tag

def xml_to_dict(element):
    result = {}
    children = list(element)

    if children:
        child_dict = {}
        for child in children:
            tag = strip_namespace(child.tag)
            child_result = xml_to_dict(child)

            if tag not in child_dict:
                child_dict[tag] = child_result
            else:
                if not isinstance(child_dict[tag], list):
                    child_dict[tag] = [child_dict[tag]]
                child_dict[tag].append(child_result)

        return child_dict
    else:
        return element.text.strip() if element.text else ""


def parse_xml_file(file_path):
    # takes an xml file and returns a parsed representation depending on the root tag
    tree = ET.parse(file_path)
    root = tree.getroot()
    root_tag = strip_namespace(root.tag)

    # Case 1: Civ4GameText -> dict keyed by <Tag>
    if root_tag == "Civ4GameText":
        result = {}
        for text_entry in root:

            entry_dict = xml_to_dict(text_entry)
            key = entry_dict.get("Tag")
            if key:
                result[key] = entry_dict

        return result

    # Case 2: Civ4ArtDefines -> dict keyed by <Type>
    case2 = ["Civ4ArtDefines", "Civ4PlayerColorInfos", "Civ4ColorVals"]
    if root_tag in case2:
        result = {}
        for category in root:
            for art_entry in category:
                entry_dict = xml_to_dict(art_entry)
                key = entry_dict.get("Type")
                if key:
                    result[key] = entry_dict

        return result

    # Case 3: all others -> list of entries, skipping the first two levels
    result = []
    if len(root) > 0:
        container = root[0]
        for item in container:
            result.append(xml_to_dict(item))

    return result



def buildButtonLookup():
    """
    Build a lookup table for button locations. Start with the basegame, then add Warlords and BTS and then the mod.
    
    Result should be a mapping of relative button path to exact file path.
    """
    paths = [
            config.INPUT_PATH.parent.parent.parent / "Assets" , # basegame
            config.INPUT_PATH.parent.parent.parent / "Warlords/Assets", # Warlords
            config.INPUT_PATH.parent.parent / "Assets", # BTS
            config.INPUT_PATH / "Assets", # Mod
        ]
    dict_buttonLookup = {}
    for path in paths:
        for file in path.rglob("*.dds"):
            relative_path = file.relative_to(path)
            dict_buttonLookup[str(relative_path).lower()] = str(file)
    
    return dict_buttonLookup

def load_button_from_atlas(atlas_info, buttonLookup):
    """
    Given an atlas info, load the button image from the atlas.
    """
    atlas_path = buttonLookup.get(str(atlas_info[0]).lower(), "")
    if atlas_path == "":
        print(f"Atlas path not found for {atlas_info[0]}.")
        return None
    
    img = Image.open(atlas_path)
    return img.crop(((int(atlas_info[1])-1)*64, (int(atlas_info[2])-1)*64, int(atlas_info[1])*64, int(atlas_info[2])*64))
    
def convert_button_image(button_info, buttonLookup, new_filename):
    """
    Given button info convert the button image to webp and save it to the output path.
    
    Returns the new path to the button image.
    """
    
    if button_info == "" or button_info is None or button_info == []:
        logger.warning(f"No button info for {new_filename}, skipping image conversion.")
        return config.OUTPUT_PATH / "Assets/Art/Interface/Buttons" / "Deletion.webp"
    
    
    if len(button_info)==5: # atlas info with leading comma   
        button_info_short = button_info[2:]
        file_path = Path(f"Art/Interface/Atlas/{Path(button_info[2]).stem}_{button_info[3]}_{button_info[4]}.webp")
    elif len(button_info)==4: # atlas info
        button_info_short = button_info[1:]
        file_path = Path(f"Art/Interface/Atlas/{Path(button_info[1]).stem}_{button_info[2]}_{button_info[3]}.webp")
    elif len(button_info)==3: # normal atlas path
        button_info_short = button_info
        file_path = Path(f"Art/Interface/Atlas/{Path(button_info[0]).stem}_{button_info[1]}_{button_info[2]}.webp")
    elif len(button_info)==2: # weird path
        button_info_short = button_info[1]
        file_path = Path(button_info).with_suffix(".webp")
    elif type(button_info)==str: # normal path
        button_info_short = button_info
        file_path = Path(button_info).with_suffix(".webp")
    else:
        logger.warning(f"Unknown button format for {button_info}, skipping image conversion.")
        return config.OUTPUT_PATH / "Assets/Art/Interface/Buttons" / "Deletion.webp"

    if type(button_info_short) is list:
        # load button from atlas
        img = load_button_from_atlas(button_info_short, buttonLookup)
        if img is None:
            print(f"Could not load button from atlas {button_info}.")
            return ""
    else:
        absolute_button_path = buttonLookup.get(str(button_info_short).lower(), "")
        if absolute_button_path == "":
            print(f"Button path not found for {button_info}.")
            return ""
        img = Image.open(absolute_button_path)

    output_path = config.OUTPUT_PATH / f"Assets/Art/Interface/Buttons/{new_filename}.webp"
    img.save(output_path, lossless=True)
    return output_path


## dObjcetXML should be a list of objects eg civs, features, terrains, etc. ggf. a dict with "0", "1", etc. as keys, 
# and the infos as dicts. to keep it consisten with the other xmls?
## dArtXML, should be a dict of ART defines, that uses the "Type" tag as a key, and the infos as a dict.
## dTxtXML should be a dict of text defines, that uses the "tag" tag as a key, and the infos as a dict
## prepping the results of parse_xml should happen in xml_parser.py
## button_Lookup should be a dict of button paths

### resolving xml tags ###
def update_GameObject_infos(iObject, LGameObjectXML, dArtXML, dTextXML, dPlayerColorXML, dColorXML, button_Lookup):

    ## update description in place to english name
    description_tag = LGameObjectXML[iObject]["Description"]
    text_info = dTextXML.get(description_tag, description_tag)
    if text_info == description_tag:
        text = description_tag
    else:
        text = text_info.get("English", description_tag) 
    LGameObjectXML[iObject]["Description"] = text
    
    ## update short description. only civs have short descriptions, so check if it exists first
    if "ShortDescription" in LGameObjectXML[iObject]:
        short_description_tag = LGameObjectXML[iObject]["ShortDescription"]
        short_text_info = dTextXML.get(short_description_tag, short_description_tag)
        if short_text_info == short_description_tag:
            short_text = short_description_tag
        else:
            short_text = short_text_info.get("English", short_description_tag) 
        LGameObjectXML[iObject]["ShortDescription"] = short_text

    # update ArteDefineTag to path of button image
    # Religions dont have an ArtDefineTag, so check if it exists first
    if "ArtDefineTag" in LGameObjectXML[iObject]:
        art_define_tag = LGameObjectXML[iObject]["ArtDefineTag"]
        art_info = dArtXML[art_define_tag]
        value = art_info["Button"].split(',')
        button_info = value[2:] if len(value) > 1 else value[0]
    elif "Button" in LGameObjectXML[iObject]: # case Religion
        button_info = LGameObjectXML[iObject].get("Button", "") 
    else:
        button_info = ""
    new_path = convert_button_image(button_info, button_Lookup, text)
    LGameObjectXML[iObject]["ArtDefineTag"] = new_path

    # update Color
    
    if "DefaultPlayerColor" in LGameObjectXML[iObject]:
        #print(f"Updating color for {LGameObjectXML[iObject]['Description']}")
        color_infos = dPlayerColorXML.get(LGameObjectXML[iObject]["DefaultPlayerColor"])
        color_infos_new = color_infos.copy()

        if color_infos:
            for ColorCategory, color in color_infos.items():
                if ColorCategory != "Type":
                    color_values = dColorXML.get(color, {})
                    R = float(color_values.get("fRed", 0.0))
                    G = float(color_values.get("fGreen", 0.0))
                    B = float(color_values.get("fBlue", 0.0))
                    A = float(color_values.get("fAlpha", 1.0))
                    color_infos_new[ColorCategory] = (round(R*255), round(G*255), round(B*255), round(A*255))
                    
                    #print(f"Updated color for {LGameObjectXML[iObject]['Description']} - {ColorCategory}: {color_infos_new[ColorCategory]}")
        LGameObjectXML[iObject]["Color"] = color_infos_new

    
    
    

def update_all_infos(LGameObjectXML, dArtXML, dTextXML, dPlayerColorXML = None, dColorXML= None):
    # iteriere über alle Objecte (civs, religions, boni, etc.) aus der LGameObjectXML und extrahiere die Infos für alle Objecte
    # das erste object hat die ID 0, die zweite die ID 1 etc.
    button_Lookup = buildButtonLookup()
    for iObject, dObject_info in enumerate(LGameObjectXML):
        update_GameObject_infos(iObject, LGameObjectXML, dArtXML, dTextXML, dPlayerColorXML, dColorXML, button_Lookup)
