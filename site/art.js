(() => {
  const brass = 'fill="currentColor" fill-opacity=".09"';
  const etching = 'opacity=".48" stroke-width="1"';
  const guides = 'opacity=".24" stroke-width=".8"';

  function gearOutline() {
    // Each tooth has two shoulders and a flat tip.
    const tooth = [[0, 49], [.16, 49], [.23, 58], [.63, 58], [.70, 49]];
    return Array.from({ length: 12 }, (_, index) =>
      tooth.map(([fraction, radius]) => {
        const angle = (index + fraction) * Math.PI / 6;
        const x = 150 + radius * Math.cos(angle);
        const y = 76 + radius * Math.sin(angle);
        return x.toFixed(2) + ',' + y.toFixed(2);
      }).join(' ')
    ).join(' ');
  }

  const engravings = {
    init: `
      <path d="m65 85 43 23 126-34v31l-126 34-43-23Zm0 0 126-34 43 23m-126 34v31" ${brass}/>
      <path d="m86 91 123-33m-106 43 123-33m-110 54 109-29" ${etching}/>
      <path d="m76 81-3-47 21-6 7 9 23-6 4 36Z" ${brass}/>
      <path d="m121 87-3-54 21-6 7 9 24-7 4 43Z" ${brass}/>
      <path d="m165 93-3-57 21-6 7 9 24-7 4 46Z" ${brass}/>
      <path d="m82 49 24-7m-24 13 14-4m31-3 25-7m-25 13 14-4m30 1 25-7m-24 13 14-4m-111 43 23 12m-23-5 15 8m32 3 35-9" ${etching}/>
      <path d="M63 27v-8h22m130 0h22v8m5 74 10-3m-10 10 10-3M48 94l10 5m-10 2 10 5" ${guides}/>
    `,
    'now-what': `
      <circle cx="150" cy="76" r="52" ${brass}/>
      <circle cx="150" cy="76" r="45" ${etching}/>
      <path d="M150 31v9m45 36h-9m-36 45v-9m-45-36h9m5-31 6 6m57-6-6 6m6 57-6-6m-57 6 6-6" ${etching}/>
      <path d="m176 47-18 37-34 21 18-37 34-21Z" ${brass}/>
      <path d="m176 47-26 29 8 8m-8-8-26 29m18-37 8 8" />
      <path d="m146 18 4-6 4 6m-4-1v6m0 106v9M98 76H65m137 0h33m-139 0-5-5m5 5-5 5m113-5 5-5m-5 5 5 5" ${etching}/>
      <circle cx="150" cy="76" r="60" stroke-dasharray="1 5" ${guides}/>
      <path d="m65 97 23 10m124 2 24-11M69 51l18-10m126 0 18 10" ${guides}/>
    `,
    clarify: `
      <path d="m143 23 57 99H86l57-99Z" ${brass}/>
      <path d="m143 23 31 4 57 95h-31m-26-95 26 95" />
      <path d="M40 77h72l55-14 91-25m-87 30 88-10m-83 16 84 5m-81 1 77 19m-72-13 68 34" ${etching}/>
      <path d="M36 72h78m-81 10h73M39 77l8-5m-8 5 8 5" />
      <path d="m99 118 55-90m-50 90 53-86m-48 86 51-82m-46 82 48-79m-43 79 46-75m-41 75 43-71" ${guides}/>
      <path d="M85 130h145m-145-4v8m145-8v8m-87-121v10m31-9v12m53 7 8-8m-4 0h4v4" ${guides}/>
    `,
    domain: `
      <path d="m127 20-29 5-24 18-15 33 12 38 29 15 27-9 14-35-9-24 7-19-12-22ZM139 42l27-19 47 4 26 19 9 23-19 23-31 4-27-12-30 1-9-24ZM127 120l14-35 30-1 27 12 31-4 7 22-21 17-28 3-27-14-33 0Z" ${brass}/>
      <path d="m83 83 21-31 73 4 36 11m-109-15 7 58 46-10 48 10m-28-54-20 44m48 10 8-43" stroke-dasharray="3 4" ${etching}/>
      <g fill="currentColor" stroke="none">
        <circle cx="83" cy="83" r="3"/><circle cx="104" cy="52" r="4"/><circle cx="111" cy="110" r="3"/>
        <circle cx="177" cy="56" r="4"/><circle cx="213" cy="67" r="3"/><circle cx="157" cy="100" r="4"/><circle cx="205" cy="110" r="3"/>
      </g>
      <path d="m65 75 17-24m-15 29 15-22m-14 27 12-17m99-39 30 2m-24 3 28 2m-17 1 21 3m-64 70h14l20 12m-44-11 13 3m45 13 17-12" ${guides}/>
    `,
    decide: `
      <path d="M147 38h6v78h-6ZM125 116h50l11 12h-72l11-12Zm-16 13h82v5h-82Z" ${brass}/>
      <path d="m77 58 146-24 2 7-146 24Z" ${brass}/>
      <circle cx="150" cy="49" r="8" ${brass}/>
      <path d="M145 36v-7l5-8 5 8v7M78 64l-27 36h55L78 64ZM223 41l-26 39h53l-27-39Z"/>
      <path d="M51 100q27 26 55 0m91-20q27 26 53 0" ${brass}/>
      <path d="M64 104q14 10 29 0m115-20q14 10 29 0M79 69v29m144-51v31m-36 51 8 5m-84-5-8 5m46-75v54m-23 6h43" ${etching}/>
      <path d="M47 93h63m83-20h61M150 12v9m-15 9h30M67 115h22m123-20h24" ${guides}/>
    `,
    plan: `
      <path d="m66 55 57-30 54 16 55-20v79l-55 27-54-18-57 23Z" ${brass}/>
      <path d="M123 25v84m54-68v86M70 128l53-23 54 18 51-24" />
      <path d="m74 71 49-20 54 17 47-22m-150 46 49-20 54 18 47-22m-147 47 46-21 54 18 49-24M92 48v71m67-83v84m47-89v82" ${guides}/>
      <path d="m86 101 26-31 35 17 42-27 25-16" stroke-dasharray="4 5"/>
      <circle cx="86" cy="101" r="5" ${brass}/>
      <circle cx="147" cy="87" r="5" ${brass}/>
      <path d="M211 33a7 7 0 0 1 14 0c0 6-7 13-7 13s-7-7-7-13Z" ${brass}/>
      <circle cx="218" cy="33" r="2" fill="currentColor" stroke="none"/>
      <path d="m51 73-3 7 7-3m-3 0 6 7m183 25 7-4m-10 12 7-4m-94 24 10 4 9-4" ${etching}/>
    `,
    'exec-plan': `
      <circle cx="150" cy="76" r="69" stroke-dasharray="1 6" ${guides}/>
      <polygon points="${gearOutline()}" ${brass}/>
      <circle cx="150" cy="76" r="42"/>
      <circle cx="150" cy="76" r="38" ${etching}/>
      <circle cx="150" cy="76" r="19"/>
      <circle cx="150" cy="76" r="14" ${etching}/>
      <circle cx="150" cy="47" r="4" ${brass}/>
      <circle cx="175" cy="90" r="4" ${brass}/>
      <circle cx="125" cy="90" r="4" ${brass}/>
      <path d="M65 76h20m130 0h20M150 6v26m0 88v26M100 26l15 15m70 70 15 15m-100 0 15-15m70-70 15-15" ${guides}/>
      <path d="M67 58h25m-35 7h30m-21 19h23m122-13h34m-30 8h19m-41 53 13-11m-18 15 9-8" ${etching}/>
    `,
    review: `
      <path d="m70 35 99-17 18 99-100 18Z" ${brass}/>
      <path d="m81 45 100-17 17 97-100 18Z" ${brass}/>
      <path d="m103 62 47-8m-42 21 30-5m-27 17 53-9m-51 20 24-4m-22 16 38-7m-36 18 21-4" ${etching}/>
      <path d="m193 86 7-7 32 30q5 5 0 10t-10 0Z" ${brass}/>
      <circle cx="172" cy="61" r="35" ${brass}/>
      <circle cx="172" cy="61" r="29" />
      <path d="m160 61 8 8 16-17"/>
      <path d="M155 45q10-11 22-8m-26 15 2-3m38 24q-6 11-17 13m28 6 11 11m-8-13 10 10M57 44v-4h10m-7 9v-5m175 83 4-4m-1 9 6-6" ${etching}/>
    `,
    handoff: `
      <path d="M72 55h62l13 17 13-17h69m-157 44h62l13-17 13 17h69" stroke-dasharray="3 5" ${etching}/>
      <path d="M82 61h27v32H82l-15-16ZM218 61h-27v32h27l15-16Z" ${brass}/>
      <path d="M89 66h14v22H89l-11-11Zm122 0h-14v22h14l11-11Z" ${etching}/>
      <path d="m111 78 71-32q6-3 9 4l5 11q3 7-4 10l-71 32q-6 3-9-4l-5-11q-3-7 4-10Z" ${brass}/>
      <path d="m125 72 12 24m33-45 12 24m-63 2 12 24m-8-26 12 24m31-46 12 24m-9-25 12 24m-36 2 13-6" ${etching}/>
      <path d="M53 76H37m213 0h15m-16-5 5 5-5 5m-42 28h20m-5-4 5 4-5 4m-151-68h23m-5-4 5 4-5 4" ${guides}/>
    `,
    architecture: `
      <g ${brass}>
        <path d="m67 98 83-35 83 35-83 36Z"/>
        <path d="m67 98 83 36 83-36v9l-83 36-83-36Z"/>
        <path d="m90 65 60-25 60 25-60 25Z"/>
        <path d="m90 65 60 25 60-25v9l-60 25-60-25Z"/>
        <path d="m112 32 38-16 38 16-38 16Z"/>
        <path d="m112 32 38 16 38-16v9l-38 16-38-16Z"/>
      </g>
      <path d="M150 4v12m0 42v19m0 22v23m-60-48v22m120-22v22m-98-55v21m76-21v21" stroke-dasharray="2 4" ${etching}/>
      <path d="m125 29 31 13m-24-16 31 13m-24-16 31 13m-12 63 44-18m-55 23 59-24m-69 45 74-31m-63 36 72-31" ${guides}/>
      <path d="M58 67h20m-16-4-4 4 4 4m158-4h21m-4-4 4 4-4 4m-166 60 8 4m137-4-8 4" ${etching}/>
    `,
    describe: `
      <path d="m72 39 143-13 12 95-143 13Z" ${brass}/>
      <path d="m78 46 134-13 10 83-134 13Z" ${etching}/>
      <path d="m100 99 2-24 30-15 28 7 17-16 23 5 9 27-27 20-35-11-25 17Z" />
      <path d="m102 75 19 2 11-17m-11 17 10 12 16 3m13-25-13 25m13-25 30 11 19 5m-19-5-8 25m-61-26-21 22" ${etching}/>
      <path d="m91 49 9 4m-8 3 4 2m106 43 12 8m-13-3 6 4m-90 13 86-8m-90-69 88-8" ${guides}/>
      <path d="m67 94 13-46 11 2-13 46-9 14Z" ${brass}/>
      <circle cx="87" cy="44" r="6" ${brass}/>
      <path d="m66 110-5 12m16-9-3 12m157-80 13 5m-11 4 13 4m-108 80 37-3" ${guides}/>
    `,
    'implement-fix': `
      <path d="m183 23 32 11-25 15 1 16 15 6 25-15c-4 22-22 35-44 27l-69 42q-10 6-16-4t4-16l69-42c-3-17 1-30 8-40Z" ${brass}/>
      <path d="m111 113 69-42m-63 48 68-42m19-1q12-1 19-9" ${etching}/>
      <path d="m90 39 23 13v27L90 92 67 79V52Z" ${brass}/>
      <path d="m90 45 17 10v21L90 86 73 76V55Z" ${etching}/>
      <circle cx="90" cy="66" r="10"/>
      <path d="M60 66h60m-30-31v62m32-61 8-7m-3 12 9-7m79 68 20-12m-14 18 17-10" ${guides}/>
      <circle cx="111" cy="115" r="4"/>
    `,
    ship: `
      <path d="m63 98 84 17 92-17-25 26-111 3Z" ${brass}/>
      <path d="m147 115 24-86 43 63-67 23Zm-5-7-17-17 42-51Z" ${brass}/>
      <path d="m171 29 6-12v13l14 5-15 3m-22 70 51-17m-117 21 62 11 66-13" ${etching}/>
      <path d="M52 133c14-8 20 8 32 0s20 8 32 0 20 8 32 0 20 8 32 0 20 8 32 0 20 8 32 0"/>
      <path d="m105 53-10 5 9 4m-17-2 6 3M217 42l8 3-7 6M66 81h46m-55 7h45m118-14h26m-10 8h14" ${guides}/>
      <path d="m169 51 27 37m-30-28 24 30m-27-21 20 23m-22-15 16 17m-18-7 12 9" ${etching}/>
    `,
    spike: `
      <path d="M120 43h60l7 14-37 23-37-23Zm-7 14 37 23v39l-37-24Zm37 23 37-23v38l-37 24Z" ${brass}/>
      <path d="m134 48 33 2-18 12Zm-16 17 26 16v26m38-39-26 14v25m-24-27 12 11m38-11-26 17" ${etching}/>
      <path d="m143 85 12-32 12-11-12 5 14-29-35 23 16-2-10 23Z" ${brass}/>
      <path d="m96 40-12-10m12 36H66m38 24-15 12m115-63 12-10m-12 37h30m-38 24 15 12"/>
      <path d="M119 118h62l8 9h-78Zm-23 15h108M99 77l-15 5m127-5 15 5m-78-63 2-9m-49 14 6 7m91-7-5 7" ${guides}/>
    `,
    testing: `
      <path d="M96 27h42v8h-4v40l35 45q5 8-6 10H71q-10-2-6-10l35-45V35h-4Z" ${brass}/>
      <path d="M78 107c14-4 24 5 37 0s25-2 42 1l8 13q3 5-4 5H73q-7 0-4-5Z" ${brass}/>
      <path d="M191 24h23v8h-3v86a8 8 0 0 1-17 0V32h-3Zm3 68q8-6 17 0v26a8 8 0 0 1-17 0Z" ${brass}/>
      <path d="M177 84h52m-49 4v42h46V88m-52 42h58M125 54h9m-9 11h9m-9 11h9m-21 8-12 16m100-63h10m-7 10h7m-10 10h10m-7 10h7m-10 10h10" ${etching}/>
      <circle cx="115" cy="99" r="2.5"/><circle cx="123" cy="114" r="2"/><circle cx="95" cy="118" r="3"/>
      <path d="M141 23h21m-19 5h12m-89 66-13 17m185-43v49m-3-44 3-5 3 5" ${guides}/>
    `,
    tracker: `
      <path d="M57 25h186v104H57Zm0 17h186M118 42v87m64-87v87" ${brass}/>
      <path d="M67 53h38v25H67Zm0 33h38v25H67Zm63-18h40v29h-40Zm64-12h37v25h-37Zm0 34h37v25h-37Z" ${brass}/>
      <path d="M62 33h23m10 0h12m-32 27h21m-21 6h15m-15 26h21m-21 6h15m48-22h24m-24 7h16m48-20h21m-21 6h15m-15 27h21m-21 6h15" ${etching}/>
      <path d="M107 74h19m-4-4 4 4-4 4m51 4h18m-4-4 4 4-4 4M48 52v14m0 31v14m203-73v14m0 46v14" ${guides}/>
      <path d="m208 74 3 3 7-7m-10 39 3 3 7-7"/>
    `,
    triage: `
      <path d="M62 36h174v88H62Zm8 8h120v70H70Z" ${brass}/>
      <path d="M80 79h18l7-13 11 26 15-42 13 52 10-23h24"/>
      <path d="M77 57h103M77 68h103M77 79h103M77 90h103m-103 11h103M92 49v59m18-59v59m18-59v59m18-59v59m18-59v59" ${guides}/>
      <circle cx="213" cy="61" r="10"/>
      <circle cx="213" cy="91" r="8"/>
      <path d="m213 61 4-4m-4 34v-4m-11 22h23m-5 1v15c0 11-14 13-28 13h-33m-8-3 8 3-8 3m-74-17v7h20v-7m101 0v7h20v-7" ${etching}/>
      <path d="m47 70-8 9 8 9m-3-9h16m188-4h14m-12 8h8" ${guides}/>
    `,
    'ui-ux-design': `
      <path d="m65 43 123-22 15 87-123 22Z" ${brass}/>
      <path d="m69 47 115-20 2 13-115 20Zm8 18 109-19 5 26-109 19Zm7 31 50-9 3 18-50 9Zm57-10 50-9 3 18-50 9Z" ${etching}/>
      <path d="m79 51 3-1m4-1 3-1m4-1 3-1m-13 28 42-7m-42 12 30-5" ${etching}/>
      <path d="m208 42 36 83-88 15 52-98Zm0 31 19 44-45 8 26-52Z" ${brass} fill-rule="evenodd"/>
      <path d="m189 79 5 3m-11 8 5 3m-11 8 5 3m-11 8 5 3m-11 8 5 3m41 2 1 5m9-7 1 5m9-7 1 5" ${etching}/>
      <path d="m60 31 119-21m-119 16 1 10m118-31 1 10m-96 120 62-11" ${guides}/>
    `,
    'visual-validation': `
      <path d="M53 75c28-38 62-54 97-54s69 16 97 54c-28 38-62 54-97 54s-69-16-97-54Z" ${brass}/>
      <circle cx="150" cy="75" r="43" ${brass}/>
      <circle cx="150" cy="75" r="36" ${etching}/>
      <path d="m135 76 10 10 21-24"/>
      <path d="M150 32v13m0 60v13m-43-43h14m58 0h14m-73-29 9 9m42 41 9 9m-60 0 9-9m42-41 9-9" ${etching}/>
      <path d="M55 61V45h26m138 0h26v16M55 90v16h26m138 0h26V90M150 11v9m0 110v12m-92-67H39m203 0h19" ${guides}/>
    `,
    visualize: `
      <path d="M89 24h122v85H89Zm-6 0h134v7H83Zm0 78h134v7H83Z" ${brass}/>
      <path d="M122 91h-18V42m6 42 27-20 31 10 32-27"/>
      <path d="M108 45h90m-90 10h90m-90 10h90m-90 10h90m-90 10h90m-73-40v40m18-40v40m18-40v40m18-40v40" ${guides}/>
      <circle cx="110" cy="84" r="3" ${brass}/><circle cx="137" cy="64" r="3" ${brass}/>
      <circle cx="168" cy="74" r="3" ${brass}/><circle cx="200" cy="47" r="3" ${brass}/>
      <path d="M149 109v26m-20 6 20-27 21 27m-21-27 6 23m-28 4h6m35 0h6M61 49l16 7m-18 8 17 2m-14 14 14-2m150-22 16-7m-15 17 17-2m-17 14 14 2" ${etching}/>
    `,
    'simplify-code': `
      <path d="M73 33h24q20 0 32 15l20 24m-76-9h29q15 0 27 7l20 11m-76 9h29q15 0 27-7l20-11m-76 49h24q20 0 32-15l20-24" ${etching}/>
      <path d="M146 59h18l18 17-18 17h-18l-18-17Z" ${brass}/>
      <path d="M182 76h45m-8-7 9 7-9 7"/>
      <path d="m143 76 7 7 13-14"/>
      <g ${brass}>
        <circle cx="71" cy="33" r="6"/><circle cx="71" cy="63" r="6"/>
        <circle cx="71" cy="90" r="6"/><circle cx="71" cy="121" r="6"/>
        <circle cx="234" cy="76" r="6"/>
      </g>
      <path d="M62 18H48v118h14m183-76h9v32h-9m-148-69 20 7m-20 101 20-7m65-65v-9m0 43v9" ${guides}/>
    `,
    retro: `
      <path d="M205 132a69 69 0 0 0-5-101"/>
      <path d="m200 31 3 21 18-12Z" ${brass}/>
      <path d="M216 131a77 77 0 0 0 12-81M93 50a66 66 0 0 0 19 90m-28-86a73 73 0 0 0 14 83" ${guides}/>
      <circle cx="148" cy="84" r="48" ${brass}/>
      <circle cx="148" cy="84" r="41"/>
      <circle cx="148" cy="84" r="35" ${etching}/>
      <path d="M144 36v-7h-5V20h18v9h-5v7m-8-16a8 8 0 1 1 8 0" ${brass}/>
      <path d="M144 22v5m4-5v5m4-5v5M148 49v7m0 56v7m-35-35h7m56 0h7m-60-25 4 4m42 42 4 4m-50 0 4-4m42-42 4-4" ${etching}/>
      <path d="m148 84-17-20m17 20 24-9"/>
      <circle cx="148" cy="84" r="3" ${brass}/>
      <path d="m111 109 10 11m-4-10 10 11m-4-8 9 10m45-14-10 12m14-11-8 9M65 70h16m-22 8h20m-16 8h14m159-10h16m-18 8h24m-26 8h15" ${guides}/>
    `,
  };

  window.skillArt = (id) => `<svg viewBox="0 0 300 152" preserveAspectRatio="xMidYMid meet" aria-hidden="true"
    xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
    ${Object.hasOwn(engravings, id) ? engravings[id] : ''}
  </svg>`;
})();
