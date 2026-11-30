import { existsSync } from 'node:fs'
import { loadEnvFile } from 'node:process'
import { neon } from '@neon/ai-sdk-provider'
import { generateText } from 'ai'

const listOnly = process.argv[2] === '--list'

async function main() {
  if (process.argv.length > 2 && (!listOnly || process.argv.length !== 3)) {
    throw new Error('Usage: npm run neon:smoke -- [--list]')
  }

  for (const name of ['.env', '.env.local']) {
    const file = new URL(`../../${name}`, import.meta.url)
    if (existsSync(file)) {
      loadEnvFile(file)
      break
    }
  }

  const { NEON_AI_GATEWAY_BASE_URL: baseUrl, NEON_AI_GATEWAY_TOKEN: token } = process.env
  if (!baseUrl || !token) {
    throw new Error('Missing Neon AI Gateway credentials. Run neon deploy from the repo root.')
  }
  const endpoint = URL.canParse(baseUrl) ? new URL(baseUrl) : null
  if (endpoint?.protocol !== 'https:' || !endpoint.hostname.endsWith('.aws.neon.tech') ||
      !endpoint.hostname.includes('-api.ai.') || endpoint.origin !== baseUrl.replace(/\/$/, '')) {
    throw new Error('Expected the bare HTTPS Neon AI Gateway URL from neon deploy.')
  }

  let catalog
  try {
    const response = await fetch(new URL('/v1/models', endpoint), {
      headers: { Authorization: `Bearer ${token}` },
      redirect: 'error',
      signal: AbortSignal.timeout(15_000),
    })
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    catalog = await response.json()
    if (!Array.isArray(catalog.data)) throw new Error('unexpected response format')
  } catch (error) {
    const status = /^HTTP \d{3}$/.test(error?.message) ? ` (${error.message})` : ''
    throw new Error(`Could not list Neon AI Gateway models${status}.`)
  }

  const enabled = catalog.data.filter(model => model.enabled === true)
  console.log(`Enabled models (${enabled.length}/${catalog.data.length}):`)
  for (const { id } of enabled) console.log(`  ${id}`)

  if (enabled.length === 0 && catalog.data.some(model => model.unavailable_reason === 'paid_plan_required')) {
    console.log('Neon requires prepaid AI Gateway credits before this branch can serve models.')
  }
  if (listOnly) return

  const textModels = enabled.filter(model => model.architecture?.output_modalities?.includes('text'))
  const model = textModels.find(model => model.id === 'claude-haiku-4-5') ?? textModels[0]
  if (!model) throw new Error('No enabled text model; no inference request sent.')

  let text
  try {
    ({ text } = await generateText({
      model: neon(model.id),
      prompt: 'In one short sentence, explain what PostgreSQL is used for.',
      maxOutputTokens: 128,
      maxRetries: 0,
      abortSignal: AbortSignal.timeout(30_000),
    }))
  } catch (error) {
    const status = Number.isInteger(error?.statusCode) ? ` (HTTP ${error.statusCode})` : ''
    throw new Error(`Neon AI Gateway inference failed${status}.`)
  }
  if (!text.trim()) throw new Error('The model returned no text.')
  console.log(`\n${model.id}: ${text.trim()}`)
}

main().catch(error => {
  console.error(error.message)
  process.exitCode = 1
})
