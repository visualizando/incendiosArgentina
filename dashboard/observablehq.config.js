export default {
  title: "Incendios en Argentina",
  root: "src",
  output: "dist",
  base: process.env.GITHUB_ACTIONS ? "/incendiosArgentina/" : "/",
  style: "style.css",
  theme: "dashboard",
  toc: false,
  pager: false,
  footer: "Detecciones de anomalías térmicas VIIRS · NASA FIRMS"
};
