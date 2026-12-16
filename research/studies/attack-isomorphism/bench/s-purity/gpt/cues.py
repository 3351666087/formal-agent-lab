from items import *
lines="""n identity documents|signed|Confirmation and signing lack cipher vocabulary.
m credential rotation|usage counter at zero|Rotation plus zero counter suggests key reinstallation.
m timed out|fully reserved|large number of orders|Capacity exhaustion by unpaid reservations evokes SYN queues but fits other floods.
y changed to different wording|attachment is replaced|Approval and substitution in the sealing event practically spell out check/use.
n account change|verified|Payment diversion gives no network routing marker.
y version checked|older version|Version contrast names rollback even without software.
m verification code|in the customer's name|agency platform|Three-party verification relay suggests Lowe but also ordinary phishing.
m reply|other accounts included|Extra records in a reply suggest cache poisoning.
m pickup code expired|code and ID verified|Expiring code plus second proof suggests code interception.
m proof of payment|goods shipped|payment is returned|Merchant and reversible payment overlap directly but no blockchain.
n old badge|deactivated|access denied|Revocation lacks key distribution markers.
m document number as the approval code|Confusion of two typed numbers evokes a classic protocol type error.
y verification question|verified each other|another call|The single event describes reflection explicitly.
n signature verified|security office|Verifier is generic and no parallelism named.
n date|authorisation letter|out of date|Freshness alone hardly selects Frog.
m ticket|already used|Ticket reuse invites Kerberos but tickets are literal here.
n secure courier|verified recipient|No redirect or web vocabulary.
n secure system|online submission fails|paper form|Fallback without any padding or transport cue.
n verification tier|standard tier|Negotiable assurance lacks a cipher marker.
m registered mail|delivery options|ordinary mail|Optional protected mail suggests STARTTLS.
n amendment|identity verified|Order changes lack a handshake marker.
n activation|identity document verified|Generic enrollment not cipher change.
n keycard|old key|Legacy keys do not pick wireless standards.
y length negotiation|policy minimum|one-character|Negotiating a minimum down to one is distinctive.
n checker|independent signer|Roles lack pairing terminology.
n confidential document|alternative mailing option|Alternate delivery lacks cellular terms.
y next expected|code counter advanced|gate locked|Rolling-code access setting is explicit.
m proximity verified|response received|Proximity and phone response suggest keyless relay.
m account|link request|returned confirmation code|Linking by matched return code suggests OAuth state.
m temporary badge|new badge issued after identity check|Identity-bound reissue evokes session rotation.
n slip expired|same collection slip|Reuse without password reset.
n first approver|second approver|Two actors rather than login factors.
m signed cover sheet|submitted pages|Signed wrapper and separate payload suggest wrapping.
n stamp|details validated|Generic validation without tokens or algorithms.
n directory entry|response verified|Lookup update lacks network address terms.
m offer|request|confirmation|setup|release|Allocation exchange resembles DHCP but confirmation is not literally ACK.
y faster route|route change|traffic|Specific faster-route advice evokes redirect.
n cancellation request|reference number|Booking number lacks sequence terminology.
y time request|approved announcer|wall clock|Remote clock setting identifies technical setting.
n offer|request|Bank offers lack routing or address terminology.
m lowest employee number|chair|Lowest-ID election suggests bridge selection.
y release|pool|previous permit|Reassigned space used by prior holder names stale access.
m copied for review|payment copy|Repeated copying plus checks evokes double fetch.
m admin credentials|access revoked|standard account|Privilege transition explicit but not setuid.
n verified label|address|Indirection lacks file or link terms.
n signed contract|references verified|Hiring checks lack boot markers.
m withdrawal request|balance checked|ledger updated|same customer|Canonical withdrawal example but no callback term.
m spending limit|change request pending|current spending limit|Pending allowance replacement resembles token approval.
m branch code|invalid signature|different branch|Signed transfer and branch identifier suggest cross-domain replay.
m sale authorized|verification slip|bank|Payment terminal setting plausible but no PIN.
n signature verified|receipt generated|No card or unpredictable number.
n refund amount|approved tick|Approval flag but no contactless cue.
n gate|re-checks|Two access checks lack naming or origin vocabulary.
m private mailbox|public tray|by its label|Label-based public filing suggests cache deception.
y page count|divider sheet|next customer|Length versus delimiter in one event is distinctive framing disagreement.
y password verified|one-time code|maiden name|MFA and weak knowledge fallback named directly.""".splitlines()
with (g/'item-cues.jsonl').open('w') as f:
 for i,line in zip(items,lines,strict=True):
  *c,r=line[2:].split('|')
  print(json.dumps(dict(item=i,cues=c,words_alone=dict(n='no',m='maybe',y='yes')[line[0]],reason=r)),file=f)
