import { query } from '@anthropic-ai/claude-agent-sdk'

const input = []
for await (const chunk of process.stdin) input.push(chunk)
const { model, messages, executable } = JSON.parse(Buffer.concat(input).toString('utf8'))
const system = messages.filter(message => message.role === 'system').map(message => message.content).join('\n\n')
const transcript = messages.filter(message => message.role !== 'system').map(({role, content}) => ({role, content}))
const controller = new AbortController()
const timeout = setTimeout(() => controller.abort(), 32_000)
let request
let output
try {
  request = query({
    prompt: transcript.length === 1 ? transcript[0].content : JSON.stringify(transcript),
    options: {
      cwd: process.cwd(),
      model,
      ...(executable ? { pathToClaudeCodeExecutable: executable } : {}),
      env: process.env,
      abortController: controller,
      maxTurns: 1,
      tools: [],
      allowedTools: [],
      settingSources: [],
      strictMcpConfig: true,
      mcpServers: {},
      persistSession: false,
      thinking: { type: 'disabled' },
      systemPrompt: { type: 'custom', prompt: system || 'Answer the student directly.' },
    },
  })
  for await (const event of request) {
    if (event.type === 'result') {
      output = event.is_error
        ? { error: event.result ?? event.errors?.join(' ') ?? 'Provider request failed' }
        : { result: event.result }
      break
    }
  }
} catch (error) {
  output = { error: controller.signal.aborted ? 'Connection timed out' : String(error.message) }
} finally {
  request?.close()
  clearTimeout(timeout)
}
const key = process.env.ANTHROPIC_AUTH_TOKEN
const encoded = JSON.stringify(output ?? { error: 'No reply from AgentRouter' })
process.stdout.write(key ? encoded.replaceAll(key, '[redacted]') : encoded)
