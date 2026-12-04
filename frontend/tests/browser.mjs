import assert from 'node:assert/strict'
import { mkdir } from 'node:fs/promises'
import { randomUUID } from 'node:crypto'
import { after, before, test } from 'node:test'
import { fileURLToPath } from 'node:url'
import { chromium } from 'playwright'

const baseURL = process.env.NEXORA_TEST_URL ?? 'http://127.0.0.1:5173'
const output = fileURLToPath(new URL('../../test-output/verified/', import.meta.url))
let browser

before(async () => {
  browser = await chromium.launch({ executablePath: process.env.NEXORA_CHROMIUM })
  await mkdir(output, { recursive: true })
})
after(async () => browser?.close())

async function visit(options, exercise) {
  const context = await browser.newContext({ baseURL, ...options })
  const page = await context.newPage()
  const errors = []
  page.on('pageerror', error => errors.push(error.message))
  try {
    await exercise(page)
    assert.deepEqual(errors, [])
  } finally {
    await context.close()
  }
}

const heading = (page, name) => page.getByRole('heading', { name, exact: true }).first()
const button = (page, name) => page.getByRole('button', { name, exact: true })
const link = (page, name) => page.getByRole('link', { name, exact: true })
const captured = (page, name) => page.screenshot({ path: `${output}/${name}.png`, animations: 'disabled' })

async function fitsViewport(page) {
  assert.ok(await page.evaluate(width => document.documentElement.scrollWidth <= width, page.viewportSize().width), page.url())
}

test('landing interactions, all showcase stages, demo data, and workspace routes', { timeout: 90_000 }, async () => {
  await visit({ viewport: { width: 1440, height: 960 } }, async page => {
    await page.goto('/')
    await page.getByText('Arjun-Vale.docx', { exact: true }).waitFor()
    await page.locator('.hero-stage').hover({ position: { x: 280, y: 90 } })
    assert.ok(await page.locator('.hero-visual').evaluate(el => el.style.getPropertyValue('--light-x')))
    await captured(page, 'landing-desktop')
    await page.getByRole('link', { name: /Skill compatibility/ }).click()
    await heading(page, 'See the evidence behind a match').waitFor()
    await page.getByText('Synthetic demonstration', { exact: true }).waitFor()
    await captured(page, 'showcase-desktop')
    const tabs = page.getByRole('tab')
    assert.equal(await tabs.count(), 11)
    for (let index = 0; index < 11; index++) {
      await tabs.nth(index).click()
      await page.getByRole('tabpanel').locator('.stage-sample').waitFor()
      await page.getByRole('tab', { selected: true }).and(tabs.nth(index)).waitFor()
    }
    await page.getByRole('tab', { name: 'Skill matching', exact: true }).click()
    await button(page, 'Open in demo workspace').click()
    await heading(page, 'Software Engineering Intern').waitFor()
    await button(page, 'Check my match').click()
    await page.getByText('Skill compatibility', { exact: true }).waitFor()
    await page.getByText('Listed requirements met', { exact: true }).waitFor()
    await link(page, 'Plan for these skill gaps').click()
    await heading(page, 'Evidence breakdown').waitFor()
    await link(page, 'Overview').click()
    await heading(page, 'Welcome, Arjun.').waitFor()
    await heading(page, 'Roadmap progress').waitFor()
    await captured(page, 'workspace-desktop')
    await page.getByRole('button', { name: 'Notifications, 1 unread' }).click()
    const inbox = page.getByRole('dialog', { name: 'Application reminders' })
    await inbox.waitFor()
    await captured(page, 'inbox-desktop')
    await button(page, 'Mark reminder for Software Engineering Intern as read').click()
    await button(page, 'Notifications').waitFor()
    await page.keyboard.press('Escape')
    await inbox.waitFor({ state: 'hidden' })
    await page.reload()
    await button(page, 'Notifications').waitFor()
    await button(page, 'Notifications').click()
    await inbox.locator('a').waitFor()
    assert.equal(await inbox.getByText('1 unread', { exact: true }).count(), 0)
    await inbox.locator('a').click()
    await heading(page, 'Applications').waitFor()
    await page.getByLabel('Application stage').selectOption('Interview')
    await button(page, 'Save application').click()
    await page.getByText('Application updated.', { exact: true }).waitFor()
    await page.reload()
    await page.waitForFunction(() => document.querySelector('.application-editor select')?.value === 'Interview')
    await link(page, 'Interview practice').first().click()
    await page.getByLabel('Practice topic').selectOption('DSA')
    await button(page, 'Start practice').click()
    await page.locator('.practice-panel textarea').fill('I would use a hash set for duplicates and explain the time and space complexity.')
    await button(page, 'Review answer').click()
    await page.getByText('Feedback for question 1', { exact: true }).waitFor()
    await link(page, 'Resume coach').click()
    await button(page, 'Use my project evidence').click()
    await button(page, 'Get suggestions').click()
    await heading(page, 'Draft feedback').waitFor()
    await link(page, 'Settings').click()
    await heading(page, 'Your account').waitFor()
    const download = page.waitForEvent('download')
    await button(page, 'Download data export').click()
    assert.equal((await download).suggestedFilename(), 'nexora-export.json')
    await page.goto('/demo')
    await heading(page, 'Choose a student profile.').waitFor()
    assert.equal(await page.getByRole('button', { name: 'Open workspace' }).count(), 5)
    await page.locator('.persona-grid > *').filter({ has: page.getByRole('heading', { name: 'Mira Rowan' }) }).getByRole('button', { name: 'Open workspace' }).click()
    await heading(page, 'Welcome, Mira.').waitFor()
    await page.request.delete('/api/account')
  })
})

test('register, review a resume, explore careers, and persist roadmap progress', { timeout: 70_000 }, async () => {
  await visit({}, async page => {
    const sample = await page.request.post('/api/demo/arjun')
    assert.equal(sample.ok(), true)
    const [resume] = await (await page.request.get('/api/resumes')).json()
    const original = await page.request.get(`/api/resumes/${resume.id}/download`)
    assert.equal(original.ok(), true)
    await page.request.delete('/api/account')
    await page.goto('/signup')
    await page.getByLabel('Full name').fill('Browser Student')
    await page.getByLabel('Email').fill(`nexora-${randomUUID()}@example.test`)
    await page.getByLabel('Password').fill(randomUUID())
    await button(page, 'Create account').click()
    await heading(page, 'Your student profile').waitFor()
    try {
      await page.getByLabel('College or university').fill('Example Institute')
      await button(page, 'Save profile').click()
      await page.getByText('Onboarding complete', { exact: true }).waitFor()
      await link(page, 'Explore careers').click()
      await button(page, 'Mathematics').click()
      await button(page, 'Find career paths').click()
      await heading(page, 'Paths to explore').waitFor()
      await button(page, 'Choose this role').first().click()
      await heading(page, 'Evidence breakdown').waitFor()
      await link(page, 'Build a roadmap').click()
      await button(page, 'Generate roadmap').click()
      await page.getByText('Roadmap created.', { exact: true }).waitFor()
      await page.getByRole('checkbox').first().click()
      await page.getByText('Progress saved.', { exact: true }).waitFor()
      await page.reload()
      await page.getByRole('checkbox').first().waitFor()
      assert.equal(await page.getByRole('checkbox').first().isChecked(), true)
      await link(page, 'My profile & resume').click()
      await page.getByLabel('Choose a resume').setInputFiles({
        name: 'example.docx', mimeType: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', buffer: await original.body(),
      })
      await button(page, 'Upload and parse').click()
      await heading(page, 'Review extracted details').waitFor()
      await page.getByLabel('Full name').fill('Browser Student')
      await button(page, 'Confirm profile from resume').click()
      await heading(page, 'Your student profile').waitFor()
      await page.reload()
      await page.getByLabel('Full name').waitFor()
      assert.equal(await page.getByLabel('Full name').inputValue(), 'Browser Student')
      await page.locator('.resume-row').getByText(/· confirmed$/).waitFor()
    } finally {
      await page.request.delete('/api/account')
    }
  })
})

test('mobile navigation, reduced motion, empty states, and feed error recovery', { timeout: 60_000 }, async () => {
  await visit({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, reducedMotion: 'reduce' }, async page => {
    await page.goto('/')
    await page.getByText('Arjun-Vale.docx', { exact: true }).waitFor()
    await fitsViewport(page)
    await page.setViewportSize({ width: 320, height: 740 })
    await fitsViewport(page)
    await page.setViewportSize({ width: 390, height: 844 })
    assert.ok(await page.locator('.hero-orb').evaluate(el => parseFloat(getComputedStyle(el).animationDuration) <= .001))
    await captured(page, 'landing-mobile')
    await page.getByRole('navigation', { name: 'Public navigation' }).getByRole('link', { name: 'Showcase' }).click()
    await heading(page, 'See the journey unfold.').waitFor()
    await fitsViewport(page)
    await page.route('**/api/showcase', route => route.fulfill({ status: 503, json: { detail: 'Showcase is temporarily unavailable.' } }))
    await page.reload()
    await page.getByRole('alert').getByText('Showcase is temporarily unavailable.').waitFor()
    assert.equal(await button(page, 'Open in demo workspace').isDisabled(), true)
    await page.unroute('**/api/showcase')
    await button(page, 'Try again').click()
    await button(page, 'Open in demo workspace').click()
    await heading(page, 'My profile & resume').waitFor()
    await fitsViewport(page)
    await button(page, 'Open navigation').click()
    await button(page, 'Close navigation').waitFor()
    await page.keyboard.press('Escape')
    assert.equal(await button(page, 'Open navigation').getAttribute('aria-expanded'), 'false')
    await button(page, 'Open navigation').click()
    await page.getByRole('navigation', { name: 'Student workspace' }).getByRole('link', { name: 'Opportunities' }).click()
    await heading(page, 'Opportunities').waitFor()
    await page.getByRole('link', { name: /Software Engineering Intern/ }).waitFor()
    await fitsViewport(page)
    await captured(page, 'opportunities-mobile')
    await page.getByLabel('Search opportunities').fill('NoListingWithThisName-483')
    await heading(page, 'No opportunities match these filters').waitFor()
    await button(page, 'Clear filters').click()
    await page.getByRole('link', { name: /Software Engineering Intern/ }).waitFor()
    await page.request.delete('/api/account')
  })
})

test('find a published opportunity, verify its source, and save it', { skip: !process.env.NEXORA_E2E_LIVE, timeout: 45_000 }, async () => {
  await visit({}, async page => {
    const account = await page.request.post('/api/auth/register', {
      data: { name: 'Job search check', email: `nexora-${randomUUID()}@example.test`, password: randomUUID() },
    })
    assert.equal(account.status(), 201)
    try {
      await page.goto('/workspace/opportunities')
      await page.getByLabel('Search opportunities').fill('Cloudflare')
      await page.getByLabel('Employment', { exact: true }).selectOption('Internship')
      await page.locator('.job-row').filter({ hasText: 'Cloudflare' }).filter({ hasText: 'Internship' }).first().click()
      const apply = link(page, 'Open original application')
      await apply.waitFor()
      assert.match(await apply.getAttribute('href'), /^https:\/\//)
      await link(page, 'Open publishing source').waitFor()
      await button(page, 'Save opportunity').click()
      await page.getByRole('link', { name: 'Saved · View tracker', exact: true }).click()
      await page.getByLabel('Application stage').selectOption('Applied')
      await button(page, 'Save application').click()
      await page.getByText('Application updated.', { exact: true }).waitFor()
      const applications = await (await page.request.get('/api/applications')).json()
      assert.equal(applications[0].status, 'Applied')
      assert.equal(applications[0].job.demo, false)
      assert.equal(applications[0].job.employment, 'Internship')
    } finally {
      await page.request.delete('/api/account')
    }
  })
})
