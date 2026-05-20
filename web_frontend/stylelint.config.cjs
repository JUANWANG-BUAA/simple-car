module.exports = {
  extends: ['stylelint-config-standard-scss'],
  customSyntax: 'postcss-html',
  ignoreFiles: ['node_modules/**', 'dist/**', '../web_backend/app/static/**'],
  rules: {
    'alpha-value-notation': null,
    'at-rule-empty-line-before': null,
    'color-function-notation': null,
    'color-hex-length': null,
    'custom-property-pattern': null,
    'custom-property-empty-line-before': null,
    'declaration-empty-line-before': null,
    'declaration-block-single-line-max-declarations': null,
    'declaration-block-no-redundant-longhand-properties': null,
    'keyframes-name-pattern': null,
    'media-feature-range-notation': null,
    'no-descending-specificity': null,
    'no-duplicate-selectors': null,
    'property-no-vendor-prefix': null,
    'rule-empty-line-before': null,
    'selector-class-pattern': null,
    'selector-pseudo-class-no-unknown': [true, { ignorePseudoClasses: ['deep', 'global'] }],
    'value-keyword-case': null,
    'value-no-vendor-prefix': null,
    'scss/dollar-variable-pattern': null
  }
}
