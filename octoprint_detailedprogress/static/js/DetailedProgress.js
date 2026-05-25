/*
 * View model for OctoPrint-DetailedProgress
 *
 * Author: jneilliii
 * License: AGPLv3
 */
$(function() {
  function DetailedProgressViewModel(parameters) {
    var self = this;

    // assign the injected parameters, e.g.:
    self.settings = parameters[0];

    self.time_to_change = ko.observable();
    self.eta_strftime = ko.observable();
    self.etl_format = ko.observable();
    self.print_done_message = ko.observable();
    self.use_M73 = ko.observable();
    self.use_M73_R = ko.observable();
    self.show_ip_at_startup = ko.observable();
    self.all_messages = ko.observableArray();
    self.messages = ko.observableArray();

    self.onBeforeBinding = function() {
      self.time_to_change(self.settings.settings.plugins.detailedprogress.time_to_change());
      self.eta_strftime(self.settings.settings.plugins.detailedprogress.eta_strftime());
      self.etl_format(self.settings.settings.plugins.detailedprogress.etl_format());
      self.use_M73(self.settings.settings.plugins.detailedprogress.use_M73());
      self.use_M73_R(self.settings.settings.plugins.detailedprogress.use_M73_R());
      self.show_ip_at_startup(self.settings.settings.plugins.detailedprogress.show_ip_at_startup());
      self.print_done_message(self.settings.settings.plugins.detailedprogress.print_done_message());
      self.messages(self.settings.settings.plugins.detailedprogress.messages());
      self.all_messages(self.settings.settings.plugins.detailedprogress.all_messages());
    };

    self.onEventSettingsUpdated = function (payload) {
      self.time_to_change(self.settings.settings.plugins.detailedprogress.time_to_change());
      self.eta_strftime(self.settings.settings.plugins.detailedprogress.eta_strftime());
      self.etl_format(self.settings.settings.plugins.detailedprogress.etl_format());
      self.use_M73(self.settings.settings.plugins.detailedprogress.use_M73());
      self.use_M73_R(self.settings.settings.plugins.detailedprogress.use_M73_R());
      self.show_ip_at_startup(self.settings.settings.plugins.detailedprogress.show_ip_at_startup());
      self.print_done_message(self.settings.settings.plugins.detailedprogress.print_done_message());
      self.messages(self.settings.settings.plugins.detailedprogress.messages());
      self.all_messages(self.settings.settings.plugins.detailedprogress.all_messages());
    };

    $('#dtPrg_addMsg').click(function () {
      var msgToAdd = $.trim($('#dtPrg_msgToAdd').val());
      var allMessages = self.settings.settings.plugins.detailedprogress.all_messages;
      var activeMessages = self.settings.settings.plugins.detailedprogress.messages;
      // Prevent blanks and duplicates
      if (msgToAdd.length > 0 &&
        ko.utils.arrayIndexOf(allMessages(), msgToAdd) == -1) {
        allMessages.push(msgToAdd);
      }
      if (msgToAdd.length > 0 &&
        ko.utils.arrayIndexOf(activeMessages(), msgToAdd) == -1) {
        activeMessages.push(msgToAdd);
      }
      $('#dtPrg_msgToAdd').val(''); // Clear the text box
      return false;
    });

    $('#dtPrg_removeSelected').click(function () {
      var msgToRemove = $('#dtPrg_selMsg').val() || [];
      var allMessages = self.settings.settings.plugins.detailedprogress.all_messages;
      var activeMessages = self.settings.settings.plugins.detailedprogress.messages;
      if (msgToRemove.length == 0) return false;
      allMessages.removeAll(msgToRemove);
      activeMessages.removeAll(msgToRemove);
      return false;
    });
  };

  // view model class, parameters for constructor, container to bind to
  OCTOPRINT_VIEWMODELS.push([
      DetailedProgressViewModel,

      // e.g. loginStateViewModel, settingsViewModel, ...
      ["settingsViewModel"],

      // e.g. #settings_plugin_DetailedProgress, #tab_plugin_DetailedProgress, ...
      []
  ]);
});
