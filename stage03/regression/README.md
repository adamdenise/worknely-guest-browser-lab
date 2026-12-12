name: Stage 03 isolated cross-engine evidence
on:
  push:
    branches: [security/stage03-cross-engine]
    paths: ['stage03/regression/**', '.github/workflows/stage03-cross-engine.yml']
  workflow_dispatch:
permissions:
  contents: read
jobs:
  parity:
    if: github.ref == 'refs/heads/security/stage03-cross-engine'
    runs-on: ubuntu-24.04
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683
        with:
          persist-credentials: false
      - name: Verify frozen inputs
        working-directory: stage03/regression
        run: |
          sha256sum -c SHA256SUMS
          echo '795049990ca5938b34b6703f1b419d0624c1fdf425752698d64c973f03a91618  core.js' | sha256sum -c -
          echo '2b11e5b7febe01c69cbca0a9ece9d2553e89333a57f6942b74b803f86f5bf06f  cases.json' | sha256sum -c -
          echo '26508424b68340df8cbfe1e585743ab2e2dbc6aef192f024c5dea4f28860e542  cross_engine.py' | sha256sum -c -
      - name: Install test dependencies
        run: |
          python -m pip install playwright==1.56.0
          python -m playwright install --with-deps firefox webkit
      - name: Execute parity
        run: python stage03/regression/cross_engine.py
      - uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02
        if: always()
        with:
          name: stage03-cross-engine-evidence
          path: stage03/regression/cross-engine-results.json
          if-no-files-found: warn
