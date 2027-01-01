"""Campaign layer from GitHub paid-ads skills: brief, platform specs, audit."""
PLATFORM_SPECS = {
 "tiktok_reels_shorts": {"ratio":"9:16","size":(720,1280),"hook_seconds":2,"captions":True},
 "meta_feed": {"ratio":"1:1","size":(1080,1080),"hook_seconds":3,"captions":True},
 "youtube": {"ratio":"16:9","size":(1920,1080),"hook_seconds":5,"captions":True},
}
def creative_brief(product, audience, goal, platform="tiktok_reels_shorts"):
    spec = PLATFORM_SPECS.get(platform, PLATFORM_SPECS["tiktok_reels_shorts"])
    return {"product":product,"audience":audience,"goal":goal,"platform":platform,
            "spec":spec,"hook":f"Show {product} solving the problem in first {spec['hook_seconds']}s",
            "structure":["hook","feature demo","proof","offer","logo/CTA"]}
def audit_checklist(brief):
    return [f"Hook in {brief['spec']['hook_seconds']}s","Real assets used","Script first",
            "Music fits scene, not repeated","Captions readable","One continuous flow",
            "No shake","Background matches product","CTA/logo end","Audio levels checked"]
if __name__ == "__main__":
    b = creative_brief("Spotify","music lovers","installs")
    print(b); print("\n".join("- "+x for x in audit_checklist(b)))
