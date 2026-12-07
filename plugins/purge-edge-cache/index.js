// Netlify build plugin: drop the Cloudflare edge cache once the deploy is live.
//
// Cloudflare caches `/static/*` for four hours, so without this a deploy can serve the previous
// stylesheet or background for the rest of the TTL. `onSuccess` runs after the deploy is published,
// which is the only point where purging is correct — a purge during the build is refilled by traffic
// from the old origin before the new files land.
//
// Credentials come from the Netlify environment: CLOUDFLARE_PURGE_TOKEN (or CLOUDFLARE_API_TOKEN)
// and CLOUDFLARE_ZONE_ID. Without them the plugin logs and skips, so local builds and forks work.

const ZONE_NAME = 'coreypellizzi.com';
const API = 'https://api.cloudflare.com/client/v4';

const token = () => process.env.CLOUDFLARE_PURGE_TOKEN || process.env.CLOUDFLARE_API_TOKEN;

async function call(path, init = {}) {
  const response = await fetch(`${API}${path}`, {
    ...init,
    headers: {
      authorization: `Bearer ${token()}`,
      'content-type': 'application/json',
      ...(init.headers || {}),
    },
  });
  const body = await response.json();
  if (!response.ok || !body.success) {
    throw new Error(`${response.status} ${JSON.stringify(body.errors || body)}`);
  }
  return body;
}

async function resolveZoneId() {
  if (process.env.CLOUDFLARE_ZONE_ID) return process.env.CLOUDFLARE_ZONE_ID;
  const { result } = await call(`/zones?name=${ZONE_NAME}`);
  if (!result || !result.length) throw new Error(`no Cloudflare zone for ${ZONE_NAME}`);
  return result[0].id;
}

export async function onSuccess({ utils }) {
  if (!token()) {
    utils.status.show({ summary: 'Edge cache untouched', text: 'No Cloudflare token in the environment.' });
    return;
  }
  try {
    const zone = await resolveZoneId();
    await call(`/zones/${zone}/purge_cache`, {
      method: 'POST',
      body: JSON.stringify({ purge_everything: true }),
    });
    utils.status.show({ summary: 'Edge cache purged', text: `Purged every cached file for ${ZONE_NAME}.` });
  } catch (error) {
    // A failed purge must not fail a deploy that is already live; it only means the old files
    // linger for up to the four-hour TTL.
    utils.status.show({ summary: 'Edge cache purge failed', text: String(error) });
  }
}
