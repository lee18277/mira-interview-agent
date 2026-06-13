import test from 'node:test'
import assert from 'node:assert/strict'

import { parseApiResponse } from './index.js'

test('parseApiResponse returns null for 204 responses', async () => {
  const response = new Response(null, { status: 204 })

  const result = await parseApiResponse(response)

  assert.equal(result, null)
})

test('parseApiResponse reads json bodies when present', async () => {
  const response = new Response(JSON.stringify({ status: 'ok' }), {
    status: 200,
    headers: { 'Content-Type': 'application/json' },
  })

  const result = await parseApiResponse(response)

  assert.deepEqual(result, { status: 'ok' })
})

test('parseApiResponse returns text when body is not json', async () => {
  const response = new Response('plain text', {
    status: 200,
    headers: { 'Content-Type': 'text/plain' },
  })

  const result = await parseApiResponse(response)

  assert.equal(result, 'plain text')
})
