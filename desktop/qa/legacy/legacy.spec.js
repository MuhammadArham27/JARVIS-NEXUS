import {test} from '@playwright/test';
import {names,runLegacy} from './legacy-cases.mjs';
for(const name of names){
  test(name,async({page},info)=>{
    test.setTimeout(180000);
    await page.setViewportSize({width:1536,height:960});
    await runLegacy(page,name,'http://127.0.0.1:5199',()=>page.screenshot({path:info.outputPath('preview.png')}));
  });
}
