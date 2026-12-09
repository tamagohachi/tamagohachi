/**
 * hakko.3d 翻訳のご相談 フォームの中身を一括で入れるスクリプト
 * 使い方：script.google.com → 新しいプロジェクト → これを全部貼る → 保存 → 関数 setupConsultForm を実行
 * （初回は「権限を確認」→ 自分のアカウント → 許可）
 * 対象フォーム：Driveに作成済みの「hakko.3d 翻訳のご相談」
 * 何度実行しても、質問を全部消して作り直すので重複しない。
 */
const FORM_ID = '1j3c_6IrCSDJRqMK_RJFUb5Pbk53n-CX1VgmYq13spFc';

function setupConsultForm() {
  const form = FormApp.openById(FORM_ID);

  // 既存の質問をすべて削除（再実行用）
  form.getItems().forEach(function (item) { form.deleteItem(item); });

  form.setTitle('hakko.3d 翻訳のご相談');
  form.setDescription(
    'コーヒー豆を届ける方（焙煎・豆の選定と販売・輸入・産地の取材など）からの、豆の翻訳のご相談を受け付けています。\n' +
    'お話を伺ってから、こちらからプランをご提案します。\n' +
    'いただいた内容を拝見して、2日以内にご返信します。\n' +
    '翻訳動画の投稿は、1週間に1アカウントのペースです。ご相談が重なった場合は、順番にご案内します。'
  );

  // ログインなしで送れる設定
  form.setCollectEmail(false);            // メールは質問2で聞く（Googleアカウント収集はしない）
  form.setLimitOneResponsePerUser(false); // ONだとログイン必須になる
  form.setAllowResponseEdits(false);
  form.setShowLinkToRespondAgain(false);
  form.setAcceptingResponses(true);
  try { form.setRequireLogin(false); } catch (e) { /* 個人アカウントでは不要・未対応 */ }
  form.setConfirmationMessage('ご相談ありがとうございます。内容を拝見して、2日以内にご返信します。');

  // 1
  form.addTextItem().setTitle('お名前').setHelpText('屋号・店名があれば併記してください').setRequired(true);

  // 2
  form.addTextItem().setTitle('ご連絡先メールアドレス').setRequired(true)
    .setValidation(FormApp.createTextValidation()
      .requireTextIsEmail()
      .setHelpText('メールアドレスの形式で入力してください')
      .build());

  // 3
  form.addTextItem().setTitle('Instagramアカウント').setHelpText('例：@hakko.3d').setRequired(true);

  // 4
  const role = form.addCheckboxItem().setTitle('お立場').setHelpText('当てはまるものをすべて').setRequired(true);
  role.setChoices([
    role.createChoice('焙煎している'),
    role.createChoice('豆を選んで販売している'),
    role.createChoice('輸入・卸'),
    role.createChoice('産地の取材・企画'),
  ]).showOtherOption(true);

  // 5
  form.addParagraphTextItem().setTitle('翻訳してほしい豆やテーマ')
    .setHelpText('豆の名前・国・精製など、分かる範囲で');

  // 6
  form.addParagraphTextItem().setTitle('一番伝えたいこと').setRequired(true);

  // 7
  form.addTextItem().setTitle('販売ページやWebサイトのURL');

  // 8
  form.addTextItem().setTitle('ご希望の時期');

  // 9
  form.addTextItem().setTitle('hakko.3dを知ったきっかけ');

  // 10
  const consent = form.addCheckboxItem().setTitle('個人情報の取り扱い').setRequired(true)
    .setHelpText('いただいた情報は、このご相談への返信と進行のためだけに使います');
  consent.setChoices([consent.createChoice('同意します')]);

  Logger.log('回答用URL: ' + form.getPublishedUrl());
  Logger.log('短縮URL: ' + form.shortenFormUrl(form.getPublishedUrl()));
}
