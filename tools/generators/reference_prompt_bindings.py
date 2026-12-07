"""Generated prompts consumed by the reference-rendering recipes."""

PROMPT_ROOT = "prompts/sovereign-females/Female"
# A retained prompt has no source file; its virtual source path gives it a name and output folder like any other source.
RETAINED_SOURCES = {
    "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/female-alpha-prime.json": "1_Alpha/1_Prime/Female_Alpha_1_Prime.txt",
}
RETAINED_PROMPTS = tuple(RETAINED_SOURCES.values())
SHARED_PROMPTS = {
    "shared-0b-background-basic": "0_Edit/background/Female_Edit_Background_Basic.txt",
    "shared-0d-relaxed-three-quarter": "0_Edit/pose/Female_Edit_Pose_Relaxed_Three_Quarter.txt",
    "shared-0d-grounded-three-quarter": "0_Edit/pose/Female_Edit_Pose_Grounded_Three_Quarter.txt",
    "shared-0e-enhance-basic": "0_Edit/enhance/Female_Edit_Enhance_Basic.txt",
    "shared-0f-full-clothed": "0_Edit/full/Female_Edit_Full_Clothed.txt",
    "shared-1a-prime-outfit-relaxed": "1_Alpha/1_Prime/Female_Alpha_1_Prime_Outfit_Relaxed.txt",
    "shared-1a-prime-outfit-grounded": "1_Alpha/1_Prime/Female_Alpha_1_Prime_Outfit_Grounded.txt",
    "shared-0d-deluxe-seated": "0_Edit/deluxe/Female_Edit_Deluxe_Clothed_Seated.txt",
    "shared-0d-deluxe-relaxing": "0_Edit/deluxe/Female_Edit_Deluxe_Clothed_Relaxing.txt",
    "shared-0d-deluxe-side-resting": "0_Edit/deluxe/Female_Edit_Deluxe_Clothed_Side_Resting.txt",
    "shared-0d-deluxe-resting": "0_Edit/deluxe/Female_Edit_Deluxe_Clothed_Resting.txt",
    "shared-0c-cleanup-basic": "0_Edit/cleanup/Female_Edit_Cleanup_Basic.txt",
}
