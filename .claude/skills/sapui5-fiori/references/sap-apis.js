/* The SAP APIs this browser's login can reach: run on any page of the SAP system, with tx javascript:
     tx javascript "$(cat .claude/skills/sapui5-fiori/references/sap-apis.js)"            lists the released APIs (V2 services, V4 service groups)
     tx javascript "var check='API_MATERIAL_STOCK_SRV,API_PURCHASEORDER_2'; $(cat .claude/skills/sapui5-fiori/references/sap-apis.js)" gitleaks:allow
                                                                               checks each one: on, not registered, or not allowed
   It uses the page's own SAP session (no password) and reads only. See data-apis.md next to it.
   No line comments in this file: a runner that joins the lines would cut the script. */
function get(url) {
  var x = new XMLHttpRequest();
  x.open('GET', url, false);
  x.setRequestHeader('X-Requested-With', 'XMLHttpRequest');
  x.send();
  return x;
}
function code(x) {
  var m = /<code>([^<]*)<\/code>|"code"\s*:\s*"([^"]*)"/.exec(x.responseText);
  return m ? (m[1] || m[2]) : '';
}
if (typeof check !== 'undefined') {
  return check.split(',').map(function (name) {
    name = name.trim();
    var url = '/sap/opu/odata/sap/' + name + '/';
    if (/_\d+$/.test(name) && !/_SRV/.test(name)) {
      /* a V4 service group: the catalog gives the service's URL; its $metadata then says whether this user may call it */
      var group = get('/sap/opu/odata4/iwfnd/config/default/iwfnd/catalog/0002/ServiceGroups(\'' + name + '\')?$expand=DefaultSystem($expand=Services)');
      if (group.status == 401) {
        return name + ': not signed in (401): sign in to the SAP system in this page first';
      }
      if (group.status != 200) {
        return name + ': not registered (' + group.status + (code(group) ? ' ' + code(group) : '') + ')';
      }
      var services = ((JSON.parse(group.responseText).DefaultSystem || {}).Services || []).filter(function (s) { return s.ServiceId == name; });
      if (!services.length) {
        return name + ': published, but no service ' + name + ' in the group';
      }
      url = services[0].ServiceUrl.split('?')[0];
    }
    var x = get(url + '$metadata');
    var state = x.status == 200 ? 'on' : x.status == 401 ? 'not signed in' : x.status == 404 || code(x) == '/IWFND/MED/170' ? 'not registered'
      : x.status == 403 ? 'not allowed for this user' : 'error';
    return name + ': ' + state + ' (' + x.status + (code(x) ? ' ' + code(x) : '') + ')' + (x.status == 200 ? ' ' + url : '');
  }).join('\n');
}
var v2 = get("/sap/opu/odata/IWFND/CATALOGSERVICE;v=2/ServiceCollection?$select=Title,TechnicalServiceVersion&$filter=substringof('API_',TechnicalServiceName)&$format=json");
if (v2.status != 200) {
  return 'V2 catalog: ' + v2.status + ' ' + code(v2) + ' (sign in to the SAP system in this page first)';
}
var names = JSON.parse(v2.responseText).d.results.map(function (s) {
  return s.Title + (s.TechnicalServiceVersion > 1 ? ';v=000' + s.TechnicalServiceVersion : '');
}).sort();
var groups = [], skip = 0, page;
do {
  var v4 = get('/sap/opu/odata4/iwfnd/config/default/iwfnd/catalog/0002/ServiceGroups?$select=GroupId&$skip=' + skip);
  page = v4.status == 200 ? JSON.parse(v4.responseText).value : [];
  page.forEach(function (g) { if (g.GroupId.indexOf('API_') == 0) groups.push(g.GroupId); });
  skip += page.length;
} while (page.length && skip < 5000);
return 'V2 services (' + names.length + '), /sap/opu/odata/sap/<name>/:\n' + names.join('\n')
  + '\nV4 service groups (' + groups.length + ' of ' + skip + '), check one for its URL:\n' + groups.sort().join('\n');
