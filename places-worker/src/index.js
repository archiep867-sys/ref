const SITE = "https://archiep867-sys.github.io";
const PLACES = ["New York, USA","Al Wakrah, Qatar","Dubai, UAE","Riyadh, Saudi Arabia","Mumbai, India","Karachi, Pakistan","London, UK","Lisbon, Europe"];
const FOOD = ["Burgers","Sushi","Pizza","Biryani","Ramen","Tacos","Dessert","Coffee","food"];
const FIELDS = ["id","displayName","formattedAddress","rating","priceRange","regularOpeningHours","servesVegetarianFood","googleMapsUri"].map(f => "places." + f).join(",");

export default {
  async fetch(request, env) {
    const headers = { "Access-Control-Allow-Origin": SITE, "Cache-Control": "no-store" };
    const reply = (body, status = 200) => Response.json(body, { status, headers });
    if (request.headers.get("Origin") !== SITE) return reply({ error: { message: "Not allowed" } }, 403);
    const q = new URL(request.url).searchParams, place = q.get("place"), craving = q.get("craving");
    if (!PLACES.includes(place) || !FOOD.includes(craving)) return reply({ error: { message: "Unknown place or craving" } }, 400);
    const { success } = await env.LIMIT.limit({ key: request.headers.get("CF-Connecting-IP") || "unknown" });
    if (!success) return reply({ error: { message: "Too many searches. Wait a minute." } }, 429);
    const r = await fetch("https://places.googleapis.com/v1/places:searchText", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Goog-Api-Key": env.GOOGLE_PLACES_KEY, "X-Goog-FieldMask": FIELDS },
      body: JSON.stringify({ textQuery: `${craving} restaurants and cafes in ${place}`, pageSize: 8 })
    });
    return reply(await r.json(), r.status);
  }
};
