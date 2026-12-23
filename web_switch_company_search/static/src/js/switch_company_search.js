odoo.define('web_switch_company_search.SwitchCompanyMenu', function (require) {
    'use strict';

    var SwitchCompanyMenu = require('web.SwitchCompanyMenu');

    SwitchCompanyMenu.include({
        events: _.extend({}, SwitchCompanyMenu.prototype.events, {
            'click .o_switch_company_search': '_onSearchClick',
            'keydown .o_switch_company_search_input': '_onSearchKeydown',
            'input .o_switch_company_search_input': '_onSearchInput',
            'shown.bs.dropdown': '_onDropdownShown',
            'hidden.bs.dropdown': '_onDropdownHidden',
        }),

        _normalizeSearchText: function (text) {
            return (text || '')
                .toString()
                .normalize('NFD')
                .replace(/[\u0300-\u036f]/g, '')
                .toLowerCase()
                .trim();
        },

        _filterCompanies: function (rawQuery) {
            var self = this;
            var query = this._normalizeSearchText(rawQuery);
            var visibleCount = 0;

            this.$('.dropdown-item[data-menu="company"]').each(function () {
                var $item = $(this);
                var label = self._normalizeSearchText($item.text());
                var isMatch = !query || label.indexOf(query) !== -1;
                $item.toggleClass('d-none', !isMatch).toggleClass('d-flex', isMatch);
                if (isMatch) {
                    visibleCount += 1;
                }
            });

            this.$('.o_switch_company_no_result').toggleClass(
                'd-none',
                !query || visibleCount > 0
            );
        },

        _resetCompanySearch: function () {
            this.$('.o_switch_company_search_input').val('');
            this._filterCompanies('');
        },

        _onSearchClick: function (ev) {
            ev.stopPropagation();
        },

        _onSearchKeydown: function (ev) {
            if (ev.key !== 'Escape') {
                ev.stopPropagation();
            }
        },

        _onSearchInput: function (ev) {
            this._filterCompanies(ev.currentTarget.value);
        },

        _onDropdownShown: function () {
            var $input = this.$('.o_switch_company_search_input');
            if ($input.length) {
                $input.focus();
            }
        },

        _onDropdownHidden: function () {
            this._resetCompanySearch();
        },
    });
});
