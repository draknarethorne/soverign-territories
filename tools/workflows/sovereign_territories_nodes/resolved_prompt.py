"""ST Resolved Prompt: shows the prompt the engine was given, as ST Resolved Filename shows the filename
(docs/design/st-comfyui-panels.md, "Resolved prompt"). The text is also written into the workflow the image saves,
so a finished image opened in ComfyUI still shows it."""

NEGATIVE_HEADER = "Negative:"


def resolved_text(prompt: str, negative: str | None = None) -> str:
    """The prompt, then the negative under its header when one is linked and not blank."""
    text = prompt or ""
    if negative and negative.strip():
        text = f"{text.rstrip()}\n\n{NEGATIVE_HEADER}\n{negative}"
    return text


def record(extra_pnginfo, unique_id, text: str) -> bool:
    """Puts text in this node's widgets_values in the workflow the save node embeds (ComfyUI passes every node the
    same extra_pnginfo). Only a top-level node is written; an id inside a subgraph ("a:b") is left alone."""
    workflow = extra_pnginfo.get("workflow") if isinstance(extra_pnginfo, dict) else None
    if not isinstance(workflow, dict) or unique_id is None or ":" in str(unique_id):
        return False
    node = next((n for n in workflow.get("nodes") or [] if str(n.get("id")) == str(unique_id)), None)
    if node is None:
        return False
    node["widgets_values"] = [text]
    # Newer frontends also save widgets_values_named and restore from it first.
    if isinstance(node.get("widgets_values_named"), dict):
        node["widgets_values_named"]["text"] = text
    return True


class STResolvedPrompt:
    """Shows the final prompt, after ST Adaptations' swap and engine rendering, in a read-only text field."""

    CATEGORY = "Sovereign"
    RETURN_TYPES = ()
    FUNCTION = "show"
    OUTPUT_NODE = True
    DESCRIPTION = ("The prompt the engine was given: ST Adaptations' output, with its negative below when linked. "
                   "Read-only; it is saved in the image's workflow, so a finished image shows it too.")

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {"prompt": ("STRING", {"forceInput": True})},
            "optional": {
                "negative": ("STRING", {"forceInput": True}),
                # The display itself (web/resolved_prompt.js makes it read-only): a widget, so the workflow saves it.
                "text": ("STRING", {"default": "", "multiline": True, "tooltip": "The last run's prompt."}),
            },
            "hidden": {"unique_id": "UNIQUE_ID", "extra_pnginfo": "EXTRA_PNGINFO"},
        }

    @classmethod
    def IS_CHANGED(cls, **_):
        # Runs on every queue, even when the prompt is cached, so each saved image records its own prompt.
        return float("nan")

    def show(self, prompt: str, negative: str | None = None, text: str = "", unique_id=None, extra_pnginfo=None):  # noqa: ARG002
        shown = resolved_text(prompt, negative)
        record(extra_pnginfo, unique_id, shown)
        return {"ui": {"text": [shown]}}
