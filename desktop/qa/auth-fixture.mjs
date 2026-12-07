import {expect} from '@playwright/test';

const phrase = 'synthetic-qa-passphrase-only';
const token = 'synthetic-qa-session-only';
const prefix = '/nexus/complete/auth/';

export async function mockQaAuth(route, pathname, headers) {
  if (!pathname.startsWith(prefix)) return false;

  const request = route.request();
  const method = request.method();
  const action = pathname.slice(prefix.length);

  let status = 403;
  let json = {detail:'Synthetic authentication rejected'};

  if (action === 'status' && method === 'GET') {
    status = 200;
    json = {ok:true,enrolled:true};
  } else if (action === 'login' && method === 'POST') {
    if (request.postDataJSON()?.passphrase === phrase) {
      status = 200;
      json = {ok:true,token};
    }
  } else if (action === 'logout' && method === 'POST') {
    if (request.headers()['x-jarvis-session'] === token) {
      status = 200;
      json = {ok:true};
    }
  }

  await route.fulfill({status,headers,json});
  return true;
}

export async function unlockQaHud(page) {
  const dialog = page.locator('#jarvis-global-login');

  await expect(dialog).toBeVisible();

  const submit = dialog.getByRole('button',{
    name:'UNLOCK JARVIS',
    exact:true
  });

  await expect(submit).toBeEnabled();

  await dialog.getByLabel('Local passphrase').fill(phrase);
  await submit.click();

  await expect(dialog).toBeHidden();

  await expect(page.locator('#jarvis-auth-toggle'))
    .toHaveText('LOCK JARVIS');
}
