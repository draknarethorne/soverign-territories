// Generated from workflows/workspaces.json engines and versions by bin\comfy-nodes.cmd: edit that, not this.
export default {
  "standard": "qwen",
  "baseline": "V2",
  "active": [
    "V2",
    "V3"
  ],
  "standardByVersion": {
    "V2": "qwen",
    "V3": "qwen21"
  },
  "engines": {
    "qwen": {
      "label": "Qwen",
      "folder": "",
      "video": false,
      "models": [
        "qwen_image_edit",
        "qwen"
      ]
    },
    "firered": {
      "label": "FireRed",
      "folder": "firered",
      "video": false,
      "models": [
        "firered"
      ]
    },
    "minimax": {
      "label": "MiniMax",
      "folder": "",
      "video": true,
      "models": [
        "minimax"
      ]
    },
    "qwen21": {
      "label": "Qwen21",
      "folder": "qwen21",
      "video": false,
      "models": [
        "qwen_image_2.1",
        "qwen-image-2.1"
      ]
    },
    "ideogram": {
      "label": "Ideogram",
      "folder": "ideogram",
      "video": false,
      "models": [
        "ideogram"
      ]
    },
    "sensenova": {
      "label": "SenseNova",
      "folder": "sensenova",
      "video": false,
      "models": [
        "sensenova"
      ]
    }
  }
};
