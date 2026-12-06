# trippyhippies.org

The landing page of https://trippyhippies.org/: `index.html`, its stylesheet
`assets/style.css` and `favicon.ico`, copied byte for byte from the live site on
2026-12-05. The other pages it links to (`/trans-game/`, `/homework/`, `/el-pato/`, ...)
live in the same S3 bucket but are not versioned here.

## Deployment

Every push to `main` publishes the files to the root of the bucket with
[s3deploy](https://github.com/bep/s3deploy), run through the
[ksell8/s3-deploy](https://github.com/ksell8/s3-deploy) action
(`.github/workflows/deploy.yml`), the same way
[kurts-trans-game-of-life](https://github.com/ksell8/kurts-trans-game-of-life) publishes
`/trans-game/`. Pull requests only check that the site files can be staged and that the
action installs s3deploy. The workflow signs in to AWS with GitHub OIDC, so no AWS keys
are stored in GitHub. Set these repository variables (Settings > Secrets and variables >
Actions > Variables); all four are required and the deploy fails if one is missing:

- `AWS_ROLE_ARN`: the IAM role to assume. Its trust policy should allow
  `token.actions.githubusercontent.com` with audience `sts.amazonaws.com` and subject
  `repo:ksell8/trippyhippies.org:ref:refs/heads/main`.
- `AWS_REGION`: the bucket's region.
- `S3_BUCKET`: the bucket to upload to.
- `CLOUDFRONT_DISTRIBUTION_ID`: the CloudFront distribution in front of the site; its
  cache is invalidated for the changed files after every deploy.

The role needs `s3:ListBucket` and `s3:GetBucketLocation` on the bucket, `s3:PutObject`
and `s3:PutObjectAcl` on `index.html`, `favicon.ico` and `assets/*`, and
`cloudfront:GetDistribution` and `cloudfront:CreateInvalidation` on the distribution.

The bucket root also holds the other pages, so the deploy only syncs this repo's files.
s3deploy lists the whole bucket root and would plan to delete every key it does not find
in the site files; `scripts/s3deploy_ignore.py` builds an `-ignore` pattern (passed as
`S3DEPLOY_IGNORE`) that matches every key except the staged files, so s3deploy logs the
other projects' files as "ignored" and leaves them alone. Pull requests run its tests
(`python3 -m unittest discover -s tests`) and check the pattern with Go's regexp engine,
the one s3deploy uses. s3deploy also runs with `-max-delete 0` as a second guard, so it
never deletes anything: removing a file from this repo does not remove it from the site;
delete it from the bucket by hand.
