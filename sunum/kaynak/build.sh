set -e
SK="/Users/eren_mac/Library/Application Support/Claude/local-agent-mode-sessions/skills-plugin/97c1656c-6722-4634-ac62-c8cd2f33ca42/265aae80-b3c7-427b-ad60-4cfa287d28af/skills/pptx"
cd "$(dirname "$0")"
NODE_PATH=$PWD/node_modules APPLY_THEME="$SK/scripts/apply_theme.js" node deck.js "$PWD/out/Fluencify-Presentation.pptx"
../venv/bin/python "$SK/scripts/office/validate.py" out/Fluencify-Presentation.pptx | tail -1
cd out && rm -f slide-*.jpg sheet-*.jpg Fluencify-Presentation.pdf
../../venv/bin/python "$SK/scripts/office/soffice.py" --headless --convert-to pdf Fluencify-Presentation.pptx >/dev/null 2>&1
pdftoppm -jpeg -r 110 Fluencify-Presentation.pdf slide
NODE_PATH=/Volumes/e-ssd/ProjeKod/fluencify_code/web/node_modules node -e "
const sharp=require('sharp');
(async()=>{for(let g=0;g<8;g++){const ims=[];for(let i=1;i<=4;i++){const n=g*4+i;if(n>29)break;ims.push({input:'slide-'+String(n).padStart(2,'0')+'.jpg',left:((i-1)%2)*1467,top:Math.floor((i-1)/2)*825});}
await sharp({create:{width:2934,height:1650,channels:3,background:'#888'}}).composite(ims).jpeg().toFile('sheet-'+(g+1)+'.jpg');}})()"
ls sheet-*.jpg | wc -l
