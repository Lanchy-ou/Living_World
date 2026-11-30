import { copyFileSync, mkdirSync } from "node:fs";

mkdirSync("dist/licences", {recursive: true});
for (const name of ["courier-prime", "fraunces", "noto-sans-sc", "noto-serif-sc", "nunito", "shantell-sans"]) {
  copyFileSync("node_modules/@fontsource/" + name + "/LICENSE", "dist/licences/" + name + ".txt");
}
// The sliced Xiaolai package identifies OFL 1.1 in its README and LXGW in its font name table.
copyFileSync("src/styles/Xiaolai-OFL.txt", "dist/licences/xiaolai-sc.txt");
